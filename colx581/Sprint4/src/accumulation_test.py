"""
Active Learning Accumulation Test
Retrains DistilBERT+MTL with increasing proportions of AL-annotated data:
5%, 10%, 15%, 20% of the 400 bootstrapped examples (manually re-annotated).
"""

from pathlib import Path
import pandas as pd
import numpy as np
import json
import random
import spacy
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import (
    DistilBertModel,
    DistilBertTokenizerFast,
    get_linear_schedule_with_warmup,
)
from sklearn.metrics import f1_score, classification_report
from tqdm import tqdm

# ============================================================
# Config
# ============================================================
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

PROJECT_ROOT = Path(__file__).resolve().parents[3]  # Humor_Mechanism_in_Friends/
BASE_SPLIT_DIR = PROJECT_ROOT / "colx581" / "Sprint2" / "data"
AL_DIR = PROJECT_ROOT / "colx581" / "Sprint4" / "data" / "active_learning"
DEV_PATH = BASE_SPLIT_DIR / "dev.json"
TEST_PATH = BASE_SPLIT_DIR / "test.json"

EPOCHS = 10
BATCH_SIZE = 8
LR = 2e-5
WEIGHT_DECAY = 0.01
WARMUP_RATIO = 0.1
MAX_LENGTH = 128
POS_LOSS_WEIGHT = 0.25

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ============================================================
# Label mappings
# ============================================================
HUMOR_LABELS = [
    "sarcasm/irony",
    "teasing/banter",
    "self-deprecating",
    "pun",
    "other",
    "none",
]
humor_label2id = {label: i for i, label in enumerate(HUMOR_LABELS)}
humor_id2label = {i: label for label, i in humor_label2id.items()}

POS_TAGS = [
    "ADJ", "ADP", "ADV", "AUX", "CCONJ", "DET", "INTJ", "NOUN",
    "NUM", "PART", "PRON", "PROPN", "PUNCT", "SCONJ", "SYM",
    "VERB", "X", "SPACE",
]
pos_tag2id = {tag: i for i, tag in enumerate(POS_TAGS)}
NUM_POS_TAGS = len(POS_TAGS)

nlp = spacy.load("en_core_web_sm")

# ============================================================
# Data loading
# ============================================================
def load_data(path):
    df = pd.read_json(path)
    df["humor_label_id"] = df["annotation_tag"].map(humor_label2id)
    return df


# ============================================================
# Dataset
# ============================================================
class HumorPOSDataset(Dataset):
    def __init__(self, df, tokenizer, max_length=128):
        self.texts = df["line"].fillna("").tolist()
        self.humor_labels = df["humor_label_id"].tolist()
        self.tokenizer = tokenizer
        self.max_length = max_length

        self.spacy_pos_tags = []
        for text in self.texts:
            doc = nlp(text)
            self.spacy_pos_tags.append(
                [(token.text, token.pos_) for token in doc]
            )

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = self.texts[idx]
        humor_label = self.humor_labels[idx]
        spacy_tokens = self.spacy_pos_tags[idx]

        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_offsets_mapping=True,
            return_tensors="pt",
        )

        input_ids = encoding["input_ids"].squeeze(0)
        attention_mask = encoding["attention_mask"].squeeze(0)
        offset_mapping = encoding["offset_mapping"].squeeze(0)

        char_to_pos = {}
        char_pos = 0
        for token_text, pos_tag in spacy_tokens:
            start = text.find(token_text, char_pos)
            if start == -1:
                continue
            end = start + len(token_text)
            for c in range(start, end):
                char_to_pos[c] = pos_tag
            char_pos = end

        pos_labels = []
        for start, end in offset_mapping.tolist():
            if start == 0 and end == 0:
                pos_labels.append(-100)
            else:
                pos_tag = char_to_pos.get(start, "X")
                pos_labels.append(pos_tag2id.get(pos_tag, pos_tag2id["X"]))

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "humor_label": torch.tensor(humor_label, dtype=torch.long),
            "pos_labels": torch.tensor(pos_labels, dtype=torch.long),
        }


# ============================================================
# Model
# ============================================================
class DistilBertMTL(nn.Module):
    def __init__(self, num_humor_labels, num_pos_labels, dropout=0.1):
        super().__init__()
        self.distilbert = DistilBertModel.from_pretrained("distilbert-base-uncased")
        hidden_size = self.distilbert.config.hidden_size

        self.humor_dropout = nn.Dropout(dropout)
        self.humor_head = nn.Linear(hidden_size, num_humor_labels)

        self.pos_dropout = nn.Dropout(dropout)
        self.pos_head = nn.Linear(hidden_size, num_pos_labels)

    def forward(self, input_ids, attention_mask):
        outputs = self.distilbert(input_ids=input_ids, attention_mask=attention_mask)
        sequence_output = outputs.last_hidden_state

        cls_output = sequence_output[:, 0, :]
        humor_logits = self.humor_head(self.humor_dropout(cls_output))
        pos_logits = self.pos_head(self.pos_dropout(sequence_output))

        return humor_logits, pos_logits


# ============================================================
# Training and evaluation
# ============================================================
def train_epoch(model, dataloader, optimizer, scheduler, device, pos_weight):
    model.train()
    total_loss = 0
    total_humor_loss = 0
    total_pos_loss = 0

    humor_criterion = nn.CrossEntropyLoss()
    pos_criterion = nn.CrossEntropyLoss(ignore_index=-100)

    for batch in tqdm(dataloader, desc="Training"):
        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        humor_labels = batch["humor_label"].to(device)
        pos_labels = batch["pos_labels"].to(device)

        optimizer.zero_grad()

        humor_logits, pos_logits = model(input_ids, attention_mask)

        h_loss = humor_criterion(humor_logits, humor_labels)
        p_loss = pos_criterion(
            pos_logits.view(-1, NUM_POS_TAGS),
            pos_labels.view(-1),
        )
        loss = h_loss + pos_weight * p_loss

        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        scheduler.step()

        total_loss += loss.item()
        total_humor_loss += h_loss.item()
        total_pos_loss += p_loss.item()

    n = len(dataloader)
    return total_loss / n, total_humor_loss / n, total_pos_loss / n


def evaluate_model(model, dataloader, device):
    model.eval()
    all_preds = []
    all_labels = []
    all_logits = []

    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Evaluating"):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            humor_labels = batch["humor_label"]

            humor_logits, _ = model(input_ids, attention_mask)

            preds = humor_logits.argmax(dim=1).cpu().numpy()
            all_preds.extend(preds)
            all_labels.extend(humor_labels.numpy())
            all_logits.extend(humor_logits.cpu().numpy())

    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    all_logits = np.array(all_logits)

    macro_f1 = f1_score(all_labels, all_preds, average="macro")
    return macro_f1, all_preds, all_labels, all_logits


# ============================================================
# Single experiment run
# ============================================================
def run_experiment(train_path, results_dir, model_path):
    results_dir.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    train_df = load_data(train_path)
    dev_df = load_data(DEV_PATH)
    test_df = load_data(TEST_PATH)
    print(f"Train: {len(train_df)}, Dev: {len(dev_df)}, Test: {len(test_df)}")

    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

    print("Building datasets (includes spaCy POS tagging)...")
    train_dataset = HumorPOSDataset(train_df, tokenizer, MAX_LENGTH)
    dev_dataset = HumorPOSDataset(dev_df, tokenizer, MAX_LENGTH)
    test_dataset = HumorPOSDataset(test_df, tokenizer, MAX_LENGTH)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    dev_loader = DataLoader(dev_dataset, batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    model = DistilBertMTL(len(HUMOR_LABELS), NUM_POS_TAGS).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    total_steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(total_steps * WARMUP_RATIO),
        num_training_steps=total_steps,
    )

    best_f1 = 0.0
    best_epoch = 0
    for epoch in range(EPOCHS):
        train_loss, h_loss, p_loss = train_epoch(
            model, train_loader, optimizer, scheduler, DEVICE, POS_LOSS_WEIGHT
        )
        dev_f1, _, _, _ = evaluate_model(model, dev_loader, DEVICE)
        print(
            f"Epoch {epoch+1}/{EPOCHS} | "
            f"Loss: {train_loss:.4f} (humor: {h_loss:.4f}, pos: {p_loss:.4f}) | "
            f"Dev Macro F1: {dev_f1:.4f}"
        )
        if dev_f1 > best_f1:
            best_f1 = dev_f1
            best_epoch = epoch + 1
            torch.save(model.state_dict(), model_path)

    print(f"\nBest Dev Macro F1: {best_f1:.4f} at epoch {best_epoch}")

    # Evaluate best model
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))

    dev_f1, dev_preds, dev_labels, dev_logits = evaluate_model(model, dev_loader, DEVICE)
    dev_pred_labels = [humor_id2label[p] for p in dev_preds]
    dev_true_labels = [humor_id2label[t] for t in dev_labels]
    print(f"\nDEV Macro F1: {dev_f1:.4f}")
    print(classification_report(dev_true_labels, dev_pred_labels))

    test_f1, test_preds, test_labels, test_logits = evaluate_model(model, test_loader, DEVICE)
    test_pred_labels = [humor_id2label[p] for p in test_preds]
    test_true_labels = [humor_id2label[t] for t in test_labels]
    print(f"TEST Macro F1: {test_f1:.4f}")
    print(classification_report(test_true_labels, test_pred_labels))

    # Save results
    with open(results_dir / "dev_results.json", "w") as f:
        json.dump({"macro_f1": float(dev_f1), "best_epoch": best_epoch}, f, indent=4)
    with open(results_dir / "test_results.json", "w") as f:
        json.dump({"macro_f1": float(test_f1)}, f, indent=4)

    # Save predictions
    dev_records = []
    for i, row in dev_df.reset_index(drop=True).iterrows():
        dev_records.append({
            "season": row["season"],
            "episode": row["episode"],
            "speaker": row["speaker"],
            "line": row["line"],
            "gold_label": row["annotation_tag"],
            "pred_label": dev_pred_labels[i],
            "probs": torch.nn.functional.softmax(
                torch.tensor(dev_logits[i]), dim=0
            ).tolist(),
        })
    with open(results_dir / "dev_predictions.json", "w") as f:
        json.dump(dev_records, f, indent=4)

    test_records = []
    for i, row in test_df.reset_index(drop=True).iterrows():
        test_records.append({
            "season": row["season"],
            "episode": row["episode"],
            "speaker": row["speaker"],
            "line": row["line"],
            "gold_label": row["annotation_tag"],
            "pred_label": test_pred_labels[i],
            "probs": torch.nn.functional.softmax(
                torch.tensor(test_logits[i]), dim=0
            ).tolist(),
        })
    with open(results_dir / "test_predictions.json", "w") as f:
        json.dump(test_records, f, indent=4)

    print(f"Results saved to {results_dir}")
    return float(dev_f1), float(test_f1)


# ============================================================
# Accumulation test loop
# ============================================================
if __name__ == "__main__":
    print(f"Device: {DEVICE}")
    splits = ["5pct", "10pct", "15pct", "20pct"]
    summary = {}

    for split in splits:
        print(f"\n{'='*60}")
        print(f"Accumulation test: AL top {split}")
        print(f"{'='*60}")

        train_path = AL_DIR / f"train_al_{split}.json"
        results_dir = PROJECT_ROOT / "colx581" / "Sprint4" / "results" / f"al_{split}"
        model_path = PROJECT_ROOT / "colx581" / "Sprint4" / "models" / f"best_mtl_al_{split}.pt"

        dev_f1, test_f1 = run_experiment(train_path, results_dir, model_path)
        summary[split] = {"dev_f1": dev_f1, "test_f1": test_f1}

    print(f"\n{'='*60}")
    print("ACCUMULATION TEST SUMMARY")
    print(f"{'='*60}")
    for split, res in summary.items():
        print(f"AL {split}: Dev F1 = {res['dev_f1']:.4f} | Test F1 = {res['test_f1']:.4f}")

    results_summary_dir = PROJECT_ROOT / "colx581" / "Sprint4" / "results"
    results_summary_dir.mkdir(parents=True, exist_ok=True)
    with open(results_summary_dir / "accumulation_results.json", "w") as f:
        json.dump(summary, f, indent=4)
    print(f"\nSummary saved to {results_summary_dir / 'accumulation_results.json'}")