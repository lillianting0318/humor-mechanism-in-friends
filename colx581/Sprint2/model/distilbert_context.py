from pathlib import Path
import pandas as pd
from datasets import Dataset
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer,
)
from sklearn.metrics import f1_score, roc_auc_score
import json
import random
import numpy as np
import sys
import torch
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent 
sys.path.insert(0, str(BASE_DIR.parent.parent / "Sprint1" / "scripts"))

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

# Option to use lightweight speaker context or just the utterance
USE_CONTEXT = True  # set to True to use lightweight speaker context

# choose split version here
SPLIT_MODE = "episode"
if SPLIT_MODE == "episode":
    SPLIT_DIR = PROJECT_ROOT / "data" / "data_split_by_episode"
elif SPLIT_MODE == "season":
    SPLIT_DIR = PROJECT_ROOT / "data"
else:
    raise ValueError(f"Unsupported SPLIT_MODE: {SPLIT_MODE}")

train_path = SPLIT_DIR / "train.json"
dev_path = SPLIT_DIR / "dev.json"
test_path = SPLIT_DIR / "test.json"

print("Loading train from:", train_path.resolve())
print("Loading dev from:", dev_path.resolve())
print("Loading test from:", test_path.resolve())

train_df = pd.read_json(train_path)
dev_df = pd.read_json(dev_path)
test_df = pd.read_json(test_path)

label_order = [
    "sarcasm/irony",
    "teasing/banter",
    "self-deprecating",
    "pun",
    "other",
    "none",
]
label2id = {label: i for i, label in enumerate(label_order)}
id2label = {i: label for label, i in label2id.items()}

for split_df, name in [(train_df, "train"), (dev_df, "dev"), (test_df, "test")]:
    missing = set(split_df["annotation_tag"].unique()) - set(label2id.keys())
    if missing:
        raise ValueError(f"Unknown labels in {name}: {missing}")
    split_df["label"] = split_df["annotation_tag"].map(label2id)

# use the simpler utterance-only baseline by default; keep lightweight context as an option
if USE_CONTEXT:
    for split_df, name in [(train_df, "train"), (dev_df, "dev"), (test_df, "test")]:
        required_context_cols = {"speaker", "line"}
        missing_context_cols = required_context_cols - set(split_df.columns)
        if missing_context_cols:
            raise ValueError(
                f"Missing context columns in {name}: {missing_context_cols}. "
                f"Available columns: {split_df.columns.tolist()}"
            )

        speaker_text = split_df["speaker"].fillna("unknown").astype(str)
        line_text = split_df["line"].fillna("").astype(str)

        if SPLIT_MODE == "episode":
            prev_text = split_df["prev_line"].fillna("").astype(str) if "prev_line" in split_df.columns else pd.Series("", index=split_df.index)
            split_df["input_text"] = (
                "[SPK] " + speaker_text
                + " [CURR] " + line_text
                + " [PREV] " + prev_text
            )
        elif SPLIT_MODE == "season":
            split_df["input_text"] = (
                "[SPK] " + speaker_text
                + " [CURR] " + line_text
            )
        else:
            raise ValueError(f"Unsupported SPLIT_MODE: {SPLIT_MODE}")
    TEXT_COL = "input_text"
else:
    TEXT_COL = "line"

train_ds = Dataset.from_pandas(train_df[[TEXT_COL, "label"]], preserve_index=False)
dev_ds = Dataset.from_pandas(dev_df[[TEXT_COL, "label"]], preserve_index=False)
test_ds = Dataset.from_pandas(test_df[[TEXT_COL, "label"]], preserve_index=False)

tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")

def tokenize(batch):
    return tokenizer(batch[TEXT_COL], truncation=True, padding="max_length", max_length=128)

train_ds = train_ds.map(tokenize, batched=True)
dev_ds = dev_ds.map(tokenize, batched=True)
test_ds = test_ds.map(tokenize, batched=True)

model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=len(label_order),
    id2label=id2label,
    label2id=label2id,
)


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = logits.argmax(axis=1)
    probs = torch.nn.functional.softmax(torch.tensor(logits), dim=1).numpy()

    metrics = {"macro_f1": f1_score(labels, preds, average="macro")}

    try:
        metrics["macro_auc_ovr"] = roc_auc_score(
            labels,
            probs,
            multi_class="ovr",
            average="macro",
        )
    except ValueError:
        metrics["macro_auc_ovr"] = float("nan")

    return metrics

def get_predictions_with_probs(trainer, dataset):
    predictions = trainer.predict(dataset)
    logits = predictions.predictions
    probs = torch.nn.functional.softmax(torch.tensor(logits), dim=1).numpy()
    pred_ids = np.argmax(probs, axis=1)
    return pred_ids, probs

training_args = TrainingArguments(
    output_dir=str(PROJECT_ROOT / "results" / f"{'distilbert_context' if USE_CONTEXT else 'distilbert_baseline_repro'}_{SPLIT_MODE}"),
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="macro_f1",
    greater_is_better=True,
    logging_dir=str(PROJECT_ROOT / "logs"),
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    learning_rate=2e-5,
    weight_decay=0.01,
    warmup_ratio=0.1,
    num_train_epochs=5,
    seed=SEED,
    data_seed=SEED,
    report_to="none",
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_ds,
    eval_dataset=dev_ds,
    processing_class=tokenizer,
    compute_metrics=compute_metrics,
)

trainer.train()

print("\nDEV RESULTS")
dev_results = trainer.evaluate(dev_ds)
print(dev_results)

# save dev results
results_dir = PROJECT_ROOT / "results" / f"{'distilbert_context' if USE_CONTEXT else 'distilbert_baseline_repro'}_{SPLIT_MODE}"
results_dir.mkdir(parents=True, exist_ok=True)

with open(results_dir / "dev_results.json", "w") as f:
    json.dump(dev_results, f, indent=4)

print("\nTEST RESULTS")
test_results = trainer.evaluate(test_ds)
print(test_results)

# save test results
with open(results_dir / "test_results.json", "w") as f:
    json.dump(test_results, f, indent=4)

# save test predictions and probabilities for ensembling
pred_ids, probs = get_predictions_with_probs(trainer, test_ds)

test_prediction_records = []
for i, row in test_df.reset_index(drop=True).iterrows():
    test_prediction_records.append({
        "season": int(row["season"]),
        "episode": int(row["episode"]),
        "speaker": row["speaker"],
        "line": row["line"],
        "gold_label": row["annotation_tag"],
        "pred_label": id2label[int(pred_ids[i])],
        "probs": probs[i].tolist(),
    })

with open(results_dir / "test_predictions.json", "w") as f:
    json.dump(test_prediction_records, f, indent=4)


### DETAILED EVALUATION + ERROR OUTPUT ###
 
from eval_metrics import evaluate

# Get predictions on dev set
dev_predictions = trainer.predict(dev_ds)
dev_preds = dev_predictions.predictions.argmax(axis=1)
dev_true = np.array(dev_df["label"].tolist())
 
dev_pred_labels = [id2label[p] for p in dev_preds]
dev_true_labels = [id2label[t] for t in dev_true]
 
# Dev data as list of dicts (for error output)
dev_data_records = dev_df.to_dict("records")
 
# Run evaluation (prints report + saves results & errors)
evaluate(
    y_true=dev_true_labels,
    y_pred=dev_pred_labels,
    dev_data=dev_data_records,
    save_path=str(results_dir / ("distilbert_context_dev_results.md" if USE_CONTEXT else "distilbert_baseline_repro_dev_results.md")),
)