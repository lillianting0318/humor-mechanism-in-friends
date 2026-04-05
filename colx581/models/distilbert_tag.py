from pathlib import Path
import pandas as pd
from datasets import Dataset
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer,
)
from sklearn.metrics import f1_score
import json
import numpy as np
import sys
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent 
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))


# choose split version here
SPLIT_DIR = PROJECT_ROOT / "data"
# SPLIT_DIR = BASE_DIR / "data" / "data_split_tag_balanced"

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

# change this if your text column has a different name
TEXT_COL = "line"
if TEXT_COL not in train_df.columns:
    raise ValueError(f"Column '{TEXT_COL}' not found. Available columns: {train_df.columns.tolist()}")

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
    return {"macro_f1": f1_score(labels, preds, average="macro")}

training_args = TrainingArguments(
    output_dir=str(PROJECT_ROOT / "results" / "distilbert_tag"),
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="macro_f1",
    greater_is_better=True,
    logging_dir=str(PROJECT_ROOT / "logs"),
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    num_train_epochs=3,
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
results_dir = PROJECT_ROOT / "results" / "distilbert_tag"
results_dir.mkdir(parents=True, exist_ok=True)

with open(results_dir / "dev_results.json", "w") as f:
    json.dump(dev_results, f, indent=4)

print("\nTEST RESULTS")
test_results = trainer.evaluate(test_ds)
print(test_results)

# save test results
with open(results_dir / "test_results.json", "w") as f:
    json.dump(test_results, f, indent=4)


### DETAILED EVALUATION + ERROR OUTPUT ###
 
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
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
    save_path=str(results_dir / "distilbert_tag_dev_results.md"),
)