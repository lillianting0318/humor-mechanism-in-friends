"""
Ensemble Model
Combines Traditional Baseline (TF-IDF + LR) and DistilBERT predictions
using max-confidence scoring.

Scoring strategy: For each sample, both models output a probability
distribution over all 6 classes. We take the prediction from whichever
model has the higher max probability (i.e., is more confident).

Justification: The two baselines exhibit complementary error patterns.
The traditional baseline (with class_weight='balanced') over-predicts
minority humor classes, while DistilBERT collapses toward majority
classes (none/other). By deferring to the more confident model per
sample, the ensemble can leverage the traditional baseline's sensitivity
to minority classes when it is confident, while relying on DistilBERT's
stronger majority-class accuracy when it is confident.
"""

import os
import json
import numpy as np
import random
import torch
import pandas as pd
from pathlib import Path
from collections import Counter
from scipy.special import softmax

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score, confusion_matrix
from sklearn.metrics import roc_auc_score

from datasets import Dataset
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer,
)

########################### Step 0: SEED ###########################

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)


########################### Step 1: DATA LOADING ###########################

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results" / "ensemble"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

train_path = DATA_DIR / "train.json"
dev_path = DATA_DIR / "dev.json"
test_path = DATA_DIR / "test.json"

print("Loading train from:", train_path.resolve())
print("Loading dev from:", dev_path.resolve())
print("Loading test from:", test_path.resolve())

def load_data(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

train_data = load_data(train_path)
dev_data = load_data(dev_path)
test_data = load_data(test_path)

print(f"Train size: {len(train_data)}")
print(f"Dev size:   {len(dev_data)}")
print(f"Test size:  {len(test_data)}")

train_labels = [d["annotation_tag"] for d in train_data]
dev_labels = [d["annotation_tag"] for d in dev_data]
test_labels = [d["annotation_tag"] for d in test_data]

# Shared label order (must match DistilBERT's label2id)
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


########################### Step 2: TRADITIONAL BASELINE (TF-IDF + LR) ###########################
# Best config from ablation: speaker + line, C=0.1

print("\n" + "=" * 60)
print("Training Traditional Baseline (TF-IDF + LR, speaker+line, C=0.1)")
print("=" * 60)

train_texts_trad = [d["speaker"] + " " + d["line"] for d in train_data]
dev_texts_trad = [d["speaker"] + " " + d["line"] for d in dev_data]
test_texts_trad = [d["speaker"] + " " + d["line"] for d in test_data]

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    sublinear_tf=True,
    max_features=5000,
)
X_train = vectorizer.fit_transform(train_texts_trad)
X_dev = vectorizer.transform(dev_texts_trad)
X_test = vectorizer.transform(test_texts_trad)

lr_model = LogisticRegression(
    C=0.1,
    class_weight="balanced",
    max_iter=1000,
    random_state=SEED,
)
lr_model.fit(X_train, train_labels)

# Get probability distributions from LR
# LR classes may be in a different order than label_order, so we reorder
lr_classes = list(lr_model.classes_)
lr_reorder_idx = [lr_classes.index(label) for label in label_order]

lr_dev_probs = lr_model.predict_proba(X_dev)[:, lr_reorder_idx]
lr_test_probs = lr_model.predict_proba(X_test)[:, lr_reorder_idx]

print(f"LR classes order: {lr_classes}")
print(f"LR dev probs shape: {lr_dev_probs.shape}")


########################### Step 3: DISTILBERT ###########################

print("\n" + "=" * 60)
print("Training DistilBERT")
print("=" * 60)

train_df = pd.read_json(train_path)
dev_df = pd.read_json(dev_path)
test_df = pd.read_json(test_path)

for split_df, name in [(train_df, "train"), (dev_df, "dev"), (test_df, "test")]:
    split_df["label"] = split_df["annotation_tag"].map(label2id)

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

bert_model = DistilBertForSequenceClassification.from_pretrained(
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
            labels, probs, multi_class="ovr", average="macro",
        )
    except ValueError:
        metrics["macro_auc_ovr"] = float("nan")
    return metrics

training_args = TrainingArguments(
    output_dir=str(PROJECT_ROOT / "results" / "ensemble_distilbert_ckpt"),
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="macro_f1",
    greater_is_better=True,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    num_train_epochs=3,
    seed=SEED,
    data_seed=SEED,
    report_to="none",
)

trainer = Trainer(
    model=bert_model,
    args=training_args,
    train_dataset=train_ds,
    eval_dataset=dev_ds,
    processing_class=tokenizer,
    compute_metrics=compute_metrics,
)

trainer.train()

# Get probability distributions from DistilBERT (softmax over logits)
def get_bert_probs(trainer, dataset):
    predictions = trainer.predict(dataset)
    logits = predictions.predictions
    probs = torch.nn.functional.softmax(torch.tensor(logits), dim=1).numpy()
    return probs

bert_dev_probs = get_bert_probs(trainer, dev_ds)
bert_test_probs = get_bert_probs(trainer, test_ds)

print(f"BERT dev probs shape: {bert_dev_probs.shape}")


########################### Step 4: ENSEMBLE — MAX CONFIDENCE ###########################

def ensemble_max_confidence(probs_a, probs_b):
    """Pick prediction from whichever model has higher max probability."""
    max_conf_a = np.max(probs_a, axis=1)
    max_conf_b = np.max(probs_b, axis=1)
    b_wins = max_conf_b > max_conf_a

    pred_a = np.argmax(probs_a, axis=1)
    pred_b = np.argmax(probs_b, axis=1)
    ensemble_ids = np.where(b_wins, pred_b, pred_a)

    # Combined probs: take the full distribution from the winning model
    ensemble_probs = np.where(b_wins[:, None], probs_b, probs_a)

    stats = {
        "n_model_a": int((~b_wins).sum()),
        "n_model_b": int(b_wins.sum()),
        "avg_conf_a": float(max_conf_a.mean()),
        "avg_conf_b": float(max_conf_b.mean()),
    }
    return ensemble_ids, ensemble_probs, stats


print("\n" + "=" * 60)
print("Ensemble: Max-Confidence Scoring")
print("=" * 60)

# Dev ensemble
dev_ensemble_ids, dev_ensemble_probs, dev_stats = ensemble_max_confidence(lr_dev_probs, bert_dev_probs)
dev_ensemble_labels = [id2label[i] for i in dev_ensemble_ids]

print(f"\nDev — LR chosen {dev_stats['n_model_a']} times, DistilBERT chosen {dev_stats['n_model_b']} times")
print(f"LR avg max confidence:   {dev_stats['avg_conf_a']:.3f}")
print(f"BERT avg max confidence: {dev_stats['avg_conf_b']:.3f}")

# Test ensemble
test_ensemble_ids, test_ensemble_probs, test_stats = ensemble_max_confidence(lr_test_probs, bert_test_probs)
test_ensemble_labels = [id2label[i] for i in test_ensemble_ids]

print(f"\nTest — LR chosen {test_stats['n_model_a']} times, DistilBERT chosen {test_stats['n_model_b']} times")


########################### Step 5: EVALUATION ###########################

def eval_split(y_true, y_pred, y_probs, split_name):
    """Evaluate and return metrics dict."""
    macro_f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    weighted_f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)

    true_ids = [label2id[l] for l in y_true]
    try:
        macro_auc = roc_auc_score(true_ids, y_probs, multi_class="ovr", average="macro")
    except ValueError:
        macro_auc = float("nan")

    metrics = {
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "macro_auc_ovr": macro_auc,
    }

    print(f"\n{split_name}: Macro F1 = {macro_f1:.3f}, Weighted F1 = {weighted_f1:.3f}, AUC = {macro_auc:.3f}")
    return metrics


print("\n" + "=" * 60)
print("Ensemble Evaluation")
print("=" * 60)

# Compare all models on dev
lr_dev_labels = [id2label[i] for i in np.argmax(lr_dev_probs, axis=1)]
bert_dev_labels = [id2label[i] for i in np.argmax(bert_dev_probs, axis=1)]

for name, preds in [("TF-IDF + LR", lr_dev_labels),
                     ("DistilBERT", bert_dev_labels),
                     ("Ensemble", dev_ensemble_labels)]:
    mf1 = f1_score(dev_labels, preds, average="macro", zero_division=0)
    wf1 = f1_score(dev_labels, preds, average="weighted", zero_division=0)
    print(f"  {name}: Macro F1 = {mf1:.3f}, Weighted F1 = {wf1:.3f}")

# Dev metrics
print("\nDEV RESULTS")
dev_metrics = eval_split(dev_labels, dev_ensemble_labels, dev_ensemble_probs, "Dev")

with open(RESULTS_DIR / "dev_results.json", "w") as f:
    json.dump(dev_metrics, f, indent=4)

# Test metrics
print("\nTEST RESULTS")
test_metrics = eval_split(test_labels, test_ensemble_labels, test_ensemble_probs, "Test")

with open(RESULTS_DIR / "test_results.json", "w") as f:
    json.dump(test_metrics, f, indent=4)


########################### Step 6: SAVE PREDICTIONS ###########################

# Save test predictions with probabilities (for downstream ensembling)
test_prediction_records = []
for i, d in enumerate(test_data):
    test_prediction_records.append({
        "speaker": d["speaker"],
        "line": d["line"],
        "gold_label": d["annotation_tag"],
        "pred_label": test_ensemble_labels[i],
        "probs": test_ensemble_probs[i].tolist(),
    })

with open(RESULTS_DIR / "test_predictions.json", "w") as f:
    json.dump(test_prediction_records, f, indent=4)


########################### Step 7: DETAILED RESULTS + ERRORS ###########################

# Classification report + confusion matrix for dev
report = classification_report(dev_labels, dev_ensemble_labels, digits=3, zero_division=0)
labels_sorted = sorted(set(dev_labels + dev_ensemble_labels))
cm = confusion_matrix(dev_labels, dev_ensemble_labels, labels=labels_sorted)

print(f"\n{report}")
print("Confusion Matrix:")
print("Labels:", labels_sorted)
print(cm)

# Save results markdown
results_path = RESULTS_DIR / "ensemble_dev_results.md"
with open(results_path, "w") as f:
    f.write("# Ensemble (Max-Confidence: TF-IDF+LR + DistilBERT)\n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n")
    f.write(f"- Test size: {len(test_data)}\n\n")
    f.write(f"## Model Selection Stats (Dev)\n\n")
    f.write(f"- LR chosen: {dev_stats['n_model_a']} times\n")
    f.write(f"- DistilBERT chosen: {dev_stats['n_model_b']} times\n")
    f.write(f"- LR avg max confidence: {dev_stats['avg_conf_a']:.3f}\n")
    f.write(f"- BERT avg max confidence: {dev_stats['avg_conf_b']:.3f}\n\n")
    f.write(f"## Evaluation on Dev Dataset\n\n")
    f.write(f"**Macro F1: {dev_metrics['macro_f1']:.3f}**\n\n")
    f.write(f"**Weighted F1: {dev_metrics['weighted_f1']:.3f}**\n\n")
    f.write(f"**Macro AUC (OVR): {dev_metrics['macro_auc_ovr']:.3f}**\n\n")
    f.write("```text\n")
    f.write(report)
    f.write("```\n\n")
    f.write("## Confusion Matrix (rows=true, cols=predicted)\n\n")
    f.write(f"Labels: {labels_sorted}\n\n")
    f.write("```text\n")
    f.write(str(cm) + "\n")
    f.write("```\n")

# Save errors for error_analysis.py
errors = [
    (dev_data[i], dev_labels[i], dev_ensemble_labels[i])
    for i in range(len(dev_labels))
    if dev_labels[i] != dev_ensemble_labels[i]
]

errors_path = RESULTS_DIR / "ensemble_dev_errors.md"
with open(errors_path, "w") as f:
    f.write("# Ensemble — Misclassified Examples\n\n")
    f.write(f"Total errors: {len(errors)} / {len(dev_labels)}\n\n")
    for entry, true_label, pred_label in errors:
        f.write(f"Speaker: {entry['speaker']}\n\n")
        f.write(f"Line: {entry['line']}\n\n")
        f.write(f"True label: {true_label}\n\n")
        f.write(f"Predicted: {pred_label}\n\n")
        f.write("-" * 50 + "\n\n")

print(f"\nResults saved to {results_path}")
print(f"Errors saved to {errors_path}")
print(f"Test predictions saved to {RESULTS_DIR / 'test_predictions.json'}")