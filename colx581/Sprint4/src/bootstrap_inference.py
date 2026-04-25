from pathlib import Path
import json
import random
import numpy as np
import pandas as pd
import spacy
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import DistilBertModel, DistilBertTokenizerFast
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

PROJECT_ROOT = Path("Humor_Mechanism_in_Friends")

UNLABELED_PATH = PROJECT_ROOT / "colx581" / "Sprint4" / "data" / "friends_bootstrap_sample.json"
BEST_MODEL_PATH = PROJECT_ROOT / "colx581" / "Sprint4" / "models" / "best_mtl_model.pt"
OUTPUT_PATH = PROJECT_ROOT / "colx581" / "Sprint4" / "data" / "bootstrap" / "pseudo_labeled_400.json"

BATCH_SIZE = 8
MAX_LENGTH = 128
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

# ============================================================
# spaCy
# ============================================================
nlp = spacy.load("en_core_web_sm")

# ============================================================
# Dataset class for unlabeled data
# ============================================================
class UnlabeledHumorPOSDataset(Dataset):
    def __init__(self, df, tokenizer, max_length=128):
        self.df = df.reset_index(drop=True)
        self.texts = self.df["line"].fillna("").tolist()
        self.tokenizer = tokenizer
        self.max_length = max_length

        self.spacy_pos_tags = []
        for text in self.texts:
            doc = nlp(text)
            self.spacy_pos_tags.append([(token.text, token.pos_) for token in doc])

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = self.texts[idx]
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
            "pos_labels": torch.tensor(pos_labels, dtype=torch.long),
        }

# ============================================================
# Model definition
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
# Inference
# ============================================================
def predict_unlabeled(model, dataloader, device):
    model.eval()
    all_preds = []
    all_probs = []

    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Predicting unlabeled"):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)

            humor_logits, _ = model(input_ids, attention_mask)
            probs = torch.softmax(humor_logits, dim=1).cpu().numpy()
            preds = np.argmax(probs, axis=1)

            all_preds.extend(preds.tolist())
            all_probs.extend(probs.tolist())

    return all_preds, all_probs

# ============================================================
# Main
# ============================================================
def main():
    print(f"Device: {DEVICE}")
    print(f"Loading unlabeled data from: {UNLABELED_PATH}")
    print(f"Loading best model from: {BEST_MODEL_PATH}")

    df = pd.read_json(UNLABELED_PATH)
    print(f"Unlabeled examples: {len(df)}")

    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
    dataset = UnlabeledHumorPOSDataset(df, tokenizer, MAX_LENGTH)
    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=False)

    model = DistilBertMTL(
        num_humor_labels=len(HUMOR_LABELS),
        num_pos_labels=NUM_POS_TAGS,
    ).to(DEVICE)

    model.load_state_dict(torch.load(BEST_MODEL_PATH, map_location=DEVICE))

    pred_ids, probs = predict_unlabeled(model, dataloader, DEVICE)

    output_records = []
    for i, row in df.reset_index(drop=True).iterrows():
        output_records.append({
            "season": row["season"],
            "episode": row["episode"],
            "title": row.get("title", ""),
            "speaker": row.get("speaker", ""),
            "line": row["line"],
            "prev_speaker": row.get("prev_speaker", None),
            "next_speaker": row.get("next_speaker", None),
            "annotation_tag": humor_id2label[pred_ids[i]],
            "annotation_note": "pseudo-labeled by DistilBERT+POS bootstrap model",
            "probs": probs[i],
            "confidence": float(max(probs[i])),
        })

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output_records, f, indent=2, ensure_ascii=False)

    print(f"Saved pseudo-labeled data to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()