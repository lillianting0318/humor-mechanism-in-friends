"""
Tuned Ensemble Model
Explores multiple ensemble strategies beyond simple max-confidence scoring.

Strategies implemented:
1. Max-Confidence (baseline ensemble)
2. Simple Average of Probabilities — uses full distributions, not just top prediction
3. Model-Weighted Average — gives higher weight to the more accurate model (LR)
4. Class-Aware Ensemble — trusts different models for different classes based on
   per-class F1 from individual model evaluations
5. Temperature-Scaled Ensemble — applies temperature scaling to sharpen/soften
   probability distributions before combining, introducing disagreement
6. Weighted + Temperature — combines model weighting with temperature scaling
7. LR-Priority for Humor Classes — trusts LR when it predicts humor (BERT has 0 F1
   on all humor classes)
8. LR-Priority + Confidence Threshold — only trusts LR's humor prediction above a
   confidence threshold to filter false positives
9. Asymmetric Weighted Average — aggressively upweights LR beyond F1-proportional
10. Combined: LR-Priority + Temperature + Threshold — sharpens LR, softens BERT,
    then applies LR-priority with threshold
"""

import os
import json
import numpy as np
import random
import torch
import pandas as pd
from pathlib import Path
from collections import Counter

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
RESULTS_DIR = PROJECT_ROOT / "results" / "ensemble_tuned"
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


########################### Step 2: TRAIN BOTH MODELS ###########################

# --- Traditional Baseline (TF-IDF + LR) ---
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

lr_classes = list(lr_model.classes_)
lr_reorder_idx = [lr_classes.index(label) for label in label_order]
lr_dev_probs = lr_model.predict_proba(X_dev)[:, lr_reorder_idx]
lr_test_probs = lr_model.predict_proba(X_test)[:, lr_reorder_idx]

# --- DistilBERT ---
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
    output_dir=str(PROJECT_ROOT / "results" / "ensemble_tuned_distilbert_ckpt"),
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

def get_bert_probs(trainer, dataset):
    predictions = trainer.predict(dataset)
    logits = predictions.predictions
    probs = torch.nn.functional.softmax(torch.tensor(logits), dim=1).numpy()
    return probs

bert_dev_probs = get_bert_probs(trainer, dev_ds)
bert_test_probs = get_bert_probs(trainer, test_ds)


########################### Step 3: INDIVIDUAL MODEL EVALUATION ###########################

print("\n" + "=" * 60)
print("Individual Model Evaluation (Dev)")
print("=" * 60)

lr_dev_preds = [id2label[i] for i in np.argmax(lr_dev_probs, axis=1)]
bert_dev_preds = [id2label[i] for i in np.argmax(bert_dev_probs, axis=1)]

# Per-class F1 for class-aware ensemble
lr_per_class_f1 = {}
bert_per_class_f1 = {}

for i, label in enumerate(label_order):
    # Binary: is this class correct?
    lr_binary_true = [1 if l == label else 0 for l in dev_labels]
    lr_binary_pred = [1 if l == label else 0 for l in lr_dev_preds]
    bert_binary_pred = [1 if l == label else 0 for l in bert_dev_preds]

    lr_per_class_f1[label] = f1_score(lr_binary_true, lr_binary_pred, zero_division=0)
    bert_per_class_f1[label] = f1_score(lr_binary_true, bert_binary_pred, zero_division=0)

print("\nPer-class F1 comparison:")
print(f"{'Class':<20} {'LR F1':>8} {'BERT F1':>8} {'Better':>8}")
print("-" * 48)
for label in label_order:
    better = "LR" if lr_per_class_f1[label] >= bert_per_class_f1[label] else "BERT"
    print(f"{label:<20} {lr_per_class_f1[label]:>8.3f} {bert_per_class_f1[label]:>8.3f} {better:>8}")

lr_macro = f1_score(dev_labels, lr_dev_preds, average="macro", zero_division=0)
bert_macro = f1_score(dev_labels, bert_dev_preds, average="macro", zero_division=0)
print(f"\nOverall Macro F1 — LR: {lr_macro:.3f}, BERT: {bert_macro:.3f}")

# Agreement analysis
agreement = sum(1 for a, b in zip(lr_dev_preds, bert_dev_preds) if a == b)
print(f"Model agreement: {agreement}/{len(dev_labels)} ({100*agreement/len(dev_labels):.1f}%)")

both_correct = sum(1 for a, b, t in zip(lr_dev_preds, bert_dev_preds, dev_labels) if a == t and b == t)
both_wrong = sum(1 for a, b, t in zip(lr_dev_preds, bert_dev_preds, dev_labels) if a != t and b != t)
lr_only = sum(1 for a, b, t in zip(lr_dev_preds, bert_dev_preds, dev_labels) if a == t and b != t)
bert_only = sum(1 for a, b, t in zip(lr_dev_preds, bert_dev_preds, dev_labels) if a != t and b == t)
print(f"Both correct: {both_correct}, Both wrong: {both_wrong}, LR only: {lr_only}, BERT only: {bert_only}")


########################### Step 4: ENSEMBLE STRATEGIES ###########################

def apply_temperature(probs, temperature):
    """Apply temperature scaling to probability distributions."""
    # Convert probs back to log-space, scale, then re-softmax
    log_probs = np.log(probs + 1e-10)
    scaled = log_probs / temperature
    # Softmax
    exp_scaled = np.exp(scaled - np.max(scaled, axis=1, keepdims=True))
    return exp_scaled / exp_scaled.sum(axis=1, keepdims=True)


def evaluate_ensemble(y_true, y_pred, name):
    """Compute and print metrics for an ensemble strategy."""
    macro_f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    weighted_f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    accuracy = sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)
    print(f"  {name:<45} Macro F1={macro_f1:.3f}  Weighted F1={weighted_f1:.3f}  Acc={accuracy:.3f}")
    return {"name": name, "macro_f1": macro_f1, "weighted_f1": weighted_f1, "accuracy": accuracy}


print("\n" + "=" * 60)
print("Ensemble Strategy Comparison (Dev)")
print("=" * 60)

all_results = []

# --- Strategy 1: Max-Confidence (baseline) ---
lr_max = np.max(lr_dev_probs, axis=1)
bert_max = np.max(bert_dev_probs, axis=1)
bert_wins = bert_max > lr_max
preds_maxconf = [id2label[np.argmax(bert_dev_probs[i] if bert_wins[i] else lr_dev_probs[i])]
                 for i in range(len(dev_labels))]
all_results.append(evaluate_ensemble(dev_labels, preds_maxconf, "1. Max-Confidence"))

# --- Strategy 2: Simple Average of Probabilities ---
# Uses full distributions from both models equally
avg_probs = (lr_dev_probs + bert_dev_probs) / 2
preds_avg = [id2label[i] for i in np.argmax(avg_probs, axis=1)]
all_results.append(evaluate_ensemble(dev_labels, preds_avg, "2. Simple Average Probs"))

# --- Strategy 3: Model-Weighted Average ---
# LR has higher Macro F1 (0.220 vs 0.197), so upweight LR
# Weight proportional to macro F1
total_f1 = lr_macro + bert_macro
w_lr = lr_macro / total_f1
w_bert = bert_macro / total_f1
weighted_probs = w_lr * lr_dev_probs + w_bert * bert_dev_probs
preds_weighted = [id2label[i] for i in np.argmax(weighted_probs, axis=1)]
all_results.append(evaluate_ensemble(dev_labels, preds_weighted,
    f"3. Model-Weighted Avg (LR={w_lr:.2f}, BERT={w_bert:.2f})"))

# --- Strategy 4: Class-Aware Ensemble ---
# For each sample, weight models by their per-class F1 for each class,
# then pick the class with highest weighted score
class_weights_lr = np.array([lr_per_class_f1[label] for label in label_order])
class_weights_bert = np.array([bert_per_class_f1[label] for label in label_order])

# Normalize weights per class (so they sum to 1 for each class)
combined_weights = class_weights_lr + class_weights_bert + 1e-10
norm_lr = class_weights_lr / combined_weights
norm_bert = class_weights_bert / combined_weights

# Apply class-specific weights: for each class column, weight the models differently
class_aware_probs = norm_lr * lr_dev_probs + norm_bert * bert_dev_probs
preds_classaware = [id2label[i] for i in np.argmax(class_aware_probs, axis=1)]
all_results.append(evaluate_ensemble(dev_labels, preds_classaware, "4. Class-Aware Ensemble"))

# --- Strategy 5: Temperature-Scaled Ensemble ---
# DistilBERT is overconfident on none/other → high temperature softens its predictions
# LR with balanced weights is already more spread → keep temperature lower
# This introduces disagreement where BERT was overconfidently predicting none
best_temp_result = None
best_temp_f1 = 0

print("\n  Temperature scaling search:")
for lr_temp in [0.3, 0.5, 0.7, 1.0]:
    for bert_temp in [2.0, 3.0, 5.0, 8.0, 10.0]:
        lr_scaled = apply_temperature(lr_dev_probs, lr_temp)
        bert_scaled = apply_temperature(bert_dev_probs, bert_temp)
        temp_avg = (lr_scaled + bert_scaled) / 2
        temp_preds = [id2label[i] for i in np.argmax(temp_avg, axis=1)]
        mf1 = f1_score(dev_labels, temp_preds, average="macro", zero_division=0)
        if mf1 > best_temp_f1:
            best_temp_f1 = mf1
            best_temp_result = (lr_temp, bert_temp, temp_preds)

lr_t, bert_t, preds_temp = best_temp_result
all_results.append(evaluate_ensemble(dev_labels, preds_temp,
    f"5. Temperature-Scaled (LR_t={lr_t}, BERT_t={bert_t})"))

# --- Strategy 6: Model-Weighted + Temperature ---
# Combine the best temperature with model weighting
lr_scaled_best = apply_temperature(lr_dev_probs, lr_t)
bert_scaled_best = apply_temperature(bert_dev_probs, bert_t)
combined_temp_weighted = w_lr * lr_scaled_best + w_bert * bert_scaled_best
preds_temp_weighted = [id2label[i] for i in np.argmax(combined_temp_weighted, axis=1)]
all_results.append(evaluate_ensemble(dev_labels, preds_temp_weighted,
    f"6. Weighted + Temp (LR_t={lr_t}, BERT_t={bert_t})"))

# --- Strategy 7: LR-Priority for Humor Classes ---
# Key insight: BERT has 0 F1 on ALL humor classes (sarcasm, teasing, self-dep, pun).
# LR is the ONLY model that can detect humor. So: when LR predicts a humor class,
# trust LR. When both predict none/other, use BERT (higher accuracy on majority).
humor_classes = {"sarcasm/irony", "teasing/banter", "self-deprecating", "pun"}

preds_lr_priority = []
for i in range(len(dev_labels)):
    lr_pred = id2label[np.argmax(lr_dev_probs[i])]
    bert_pred = id2label[np.argmax(bert_dev_probs[i])]
    if lr_pred in humor_classes:
        preds_lr_priority.append(lr_pred)
    else:
        preds_lr_priority.append(bert_pred)
all_results.append(evaluate_ensemble(dev_labels, preds_lr_priority, "7. LR-Priority for Humor Classes"))

# --- Strategy 8: LR-Priority + Confidence Threshold ---
# Same as 7, but only trust LR's humor prediction when its confidence exceeds a threshold
best_thresh_result = None
best_thresh_f1 = 0

print("\n  LR confidence threshold search:")
for thresh in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]:
    preds_thresh = []
    for i in range(len(dev_labels)):
        lr_pred_id = np.argmax(lr_dev_probs[i])
        lr_pred = id2label[lr_pred_id]
        lr_conf = lr_dev_probs[i][lr_pred_id]
        bert_pred = id2label[np.argmax(bert_dev_probs[i])]
        if lr_pred in humor_classes and lr_conf >= thresh:
            preds_thresh.append(lr_pred)
        else:
            preds_thresh.append(bert_pred)
    mf1 = f1_score(dev_labels, preds_thresh, average="macro", zero_division=0)
    print(f"    thresh={thresh:.2f}: Macro F1={mf1:.3f}")
    if mf1 > best_thresh_f1:
        best_thresh_f1 = mf1
        best_thresh_result = (thresh, preds_thresh)

best_thresh, preds_best_thresh = best_thresh_result
all_results.append(evaluate_ensemble(dev_labels, preds_best_thresh,
    f"8. LR-Priority + Threshold ({best_thresh:.2f})"))

# --- Strategy 9: Asymmetric Weighted Average ---
# Give LR much higher weight (not just proportional to F1)
# Search over different LR weights
best_asym_result = None
best_asym_f1 = 0

print("\n  Asymmetric weight search:")
for lr_w in [0.6, 0.7, 0.8, 0.9, 0.95]:
    asym_probs = lr_w * lr_dev_probs + (1 - lr_w) * bert_dev_probs
    asym_preds = [id2label[i] for i in np.argmax(asym_probs, axis=1)]
    mf1 = f1_score(dev_labels, asym_preds, average="macro", zero_division=0)
    print(f"    LR_w={lr_w:.2f}: Macro F1={mf1:.3f}")
    if mf1 > best_asym_f1:
        best_asym_f1 = mf1
        best_asym_result = (lr_w, asym_preds)

best_lr_w, preds_asym = best_asym_result
all_results.append(evaluate_ensemble(dev_labels, preds_asym,
    f"9. Asymmetric Weighted (LR={best_lr_w:.2f})"))

# --- Strategy 10: LR-Priority + Temperature + Threshold ---
# Combine: sharpen LR, soften BERT, then use LR-priority with threshold
best_combo_result = None
best_combo_f1 = 0

print("\n  Combined strategy search:")
for lr_temp_c in [0.3, 0.5, 0.7]:
    for bert_temp_c in [5.0, 8.0, 10.0]:
        for thresh_c in [0.10, 0.15, 0.20, 0.25]:
            lr_sc = apply_temperature(lr_dev_probs, lr_temp_c)
            bert_sc = apply_temperature(bert_dev_probs, bert_temp_c)
            combo_preds = []
            for i in range(len(dev_labels)):
                lr_pred_id = np.argmax(lr_sc[i])
                lr_pred = id2label[lr_pred_id]
                lr_conf = lr_sc[i][lr_pred_id]
                bert_pred = id2label[np.argmax(bert_sc[i])]
                if lr_pred in humor_classes and lr_conf >= thresh_c:
                    combo_preds.append(lr_pred)
                else:
                    bert_pred_from_avg = id2label[np.argmax((lr_sc[i] + bert_sc[i]) / 2)]
                    combo_preds.append(bert_pred_from_avg)
            mf1 = f1_score(dev_labels, combo_preds, average="macro", zero_division=0)
            if mf1 > best_combo_f1:
                best_combo_f1 = mf1
                best_combo_result = (lr_temp_c, bert_temp_c, thresh_c, combo_preds)

combo_lr_t, combo_bert_t, combo_thresh, preds_combo = best_combo_result
all_results.append(evaluate_ensemble(dev_labels, preds_combo,
    f"10. LR-Priority+Temp+Thresh (lt={combo_lr_t},bt={combo_bert_t},th={combo_thresh})"))


########################### Step 5: SELECT BEST + EVALUATE ON TEST ###########################

print("\n" + "=" * 60)
print("Best Strategy Selection")
print("=" * 60)

best = max(all_results, key=lambda x: x["macro_f1"])
print(f"\nBest strategy: {best['name']}")
print(f"  Macro F1 = {best['macro_f1']:.3f}")

# Re-apply best strategy to test set
print("\n" + "=" * 60)
print("Test Set Evaluation (Best Strategy)")
print("=" * 60)

# Determine which strategy won and apply to test + dev
best_idx = all_results.index(best)

def apply_strategy(lr_probs, bert_probs, strategy_idx):
    """Apply the given strategy to a set of probs, return (pred_labels, ensemble_probs)."""
    n = lr_probs.shape[0]

    if strategy_idx == 0:  # Max-Confidence
        lr_mx = np.max(lr_probs, axis=1)
        bert_mx = np.max(bert_probs, axis=1)
        bw = bert_mx > lr_mx
        probs = np.where(bw[:, None], bert_probs, lr_probs)

    elif strategy_idx == 1:  # Simple Average
        probs = (lr_probs + bert_probs) / 2

    elif strategy_idx == 2:  # Model-Weighted Average
        probs = w_lr * lr_probs + w_bert * bert_probs

    elif strategy_idx == 3:  # Class-Aware
        probs = norm_lr * lr_probs + norm_bert * bert_probs

    elif strategy_idx == 4:  # Temperature-Scaled
        probs = (apply_temperature(lr_probs, lr_t) +
                 apply_temperature(bert_probs, bert_t)) / 2

    elif strategy_idx == 5:  # Weighted + Temperature
        probs = (w_lr * apply_temperature(lr_probs, lr_t) +
                 w_bert * apply_temperature(bert_probs, bert_t))

    elif strategy_idx == 6:  # LR-Priority for Humor Classes
        probs = (lr_probs + bert_probs) / 2  # base probs for output
        pred_ids = []
        for i in range(n):
            lr_pred = id2label[np.argmax(lr_probs[i])]
            if lr_pred in humor_classes:
                pred_ids.append(np.argmax(lr_probs[i]))
            else:
                pred_ids.append(np.argmax(bert_probs[i]))
        labels = [id2label[j] for j in pred_ids]
        return labels, probs

    elif strategy_idx == 7:  # LR-Priority + Threshold
        probs = (lr_probs + bert_probs) / 2
        pred_ids = []
        for i in range(n):
            lr_pred_id = np.argmax(lr_probs[i])
            lr_pred = id2label[lr_pred_id]
            lr_conf = lr_probs[i][lr_pred_id]
            if lr_pred in humor_classes and lr_conf >= best_thresh:
                pred_ids.append(lr_pred_id)
            else:
                pred_ids.append(np.argmax(bert_probs[i]))
        labels = [id2label[j] for j in pred_ids]
        return labels, probs

    elif strategy_idx == 8:  # Asymmetric Weighted
        probs = best_lr_w * lr_probs + (1 - best_lr_w) * bert_probs

    elif strategy_idx == 9:  # LR-Priority + Temp + Thresh
        lr_sc = apply_temperature(lr_probs, combo_lr_t)
        bert_sc = apply_temperature(bert_probs, combo_bert_t)
        probs = (lr_sc + bert_sc) / 2
        pred_ids = []
        for i in range(n):
            lr_pred_id = np.argmax(lr_sc[i])
            lr_pred = id2label[lr_pred_id]
            lr_conf = lr_sc[i][lr_pred_id]
            if lr_pred in humor_classes and lr_conf >= combo_thresh:
                pred_ids.append(lr_pred_id)
            else:
                pred_ids.append(np.argmax((lr_sc[i] + bert_sc[i]) / 2))
        labels = [id2label[j] for j in pred_ids]
        return labels, probs

    labels = [id2label[i] for i in np.argmax(probs, axis=1)]
    return labels, probs

test_ensemble_labels, test_ensemble_probs = apply_strategy(lr_test_probs, bert_test_probs, best_idx)
dev_ensemble_labels, dev_ensemble_probs = apply_strategy(lr_dev_probs, bert_dev_probs, best_idx)


def eval_and_save(y_true, y_pred, y_probs, split_name):
    macro_f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    weighted_f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    true_ids = [label2id[l] for l in y_true]
    try:
        macro_auc = roc_auc_score(true_ids, y_probs, multi_class="ovr", average="macro")
    except ValueError:
        macro_auc = float("nan")
    metrics = {"macro_f1": macro_f1, "weighted_f1": weighted_f1, "macro_auc_ovr": macro_auc}
    print(f"\n{split_name}: Macro F1={macro_f1:.3f}, Weighted F1={weighted_f1:.3f}, AUC={macro_auc:.3f}")
    return metrics


print("\nDEV RESULTS")
dev_metrics = eval_and_save(dev_labels, dev_ensemble_labels, dev_ensemble_probs, "Dev")
with open(RESULTS_DIR / "dev_results.json", "w") as f:
    json.dump(dev_metrics, f, indent=4)

print("\nTEST RESULTS")
test_metrics = eval_and_save(test_labels, test_ensemble_labels, test_ensemble_probs, "Test")
with open(RESULTS_DIR / "test_results.json", "w") as f:
    json.dump(test_metrics, f, indent=4)


########################### Step 6: SAVE PREDICTIONS ###########################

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


########################### Step 7: DETAILED RESULTS + DOCUMENTATION ###########################

# Classification report for dev
report = classification_report(dev_labels, dev_ensemble_labels, digits=3, zero_division=0)
labels_sorted = sorted(set(dev_labels + dev_ensemble_labels))
cm = confusion_matrix(dev_labels, dev_ensemble_labels, labels=labels_sorted)

print(f"\n{report}")
print("Confusion Matrix:")
print("Labels:", labels_sorted)
print(cm)

# Save comprehensive results markdown
results_path = RESULTS_DIR / "ensemble_tuned_dev_results.md"
with open(results_path, "w") as f:
    f.write("# Tuned Ensemble — Results & Documentation\n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n")
    f.write(f"- Test size: {len(test_data)}\n\n")

    # Individual model analysis
    f.write("## Individual Model Analysis\n\n")
    f.write(f"- LR Macro F1: {lr_macro:.3f}\n")
    f.write(f"- BERT Macro F1: {bert_macro:.3f}\n")
    f.write(f"- Model agreement: {agreement}/{len(dev_labels)} ({100*agreement/len(dev_labels):.1f}%)\n")
    f.write(f"- Both correct: {both_correct}, Both wrong: {both_wrong}, "
            f"LR only correct: {lr_only}, BERT only correct: {bert_only}\n\n")

    f.write("### Per-Class F1 Comparison\n\n")
    f.write(f"| {'Class':<20} | {'LR F1':>8} | {'BERT F1':>8} | {'Better':>8} |\n")
    f.write(f"|{'-'*22}|{'-'*10}|{'-'*10}|{'-'*10}|\n")
    for label in label_order:
        better = "LR" if lr_per_class_f1[label] >= bert_per_class_f1[label] else "BERT"
        f.write(f"| {label:<20} | {lr_per_class_f1[label]:>8.3f} | {bert_per_class_f1[label]:>8.3f} | {better:>8} |\n")

    f.write("\n**Observation:** LR (with `class_weight='balanced'`) achieves non-zero recall on "
            "minority humor classes, while DistilBERT collapses to predicting mostly `none` and `other`. "
            "This complementary bias is the key motivation for ensembling.\n\n")

    # Strategy comparison
    f.write("## Ensemble Strategy Comparison\n\n")
    f.write(f"| {'Strategy':<50} | {'Macro F1':>10} | {'Weighted F1':>12} | {'Accuracy':>10} |\n")
    f.write(f"|{'-'*52}|{'-'*12}|{'-'*14}|{'-'*12}|\n")
    for r in all_results:
        f.write(f"| {r['name']:<50} | {r['macro_f1']:>10.3f} | {r['weighted_f1']:>12.3f} | {r['accuracy']:>10.3f} |\n")

    f.write(f"\n**Best strategy: {best['name']}** (Macro F1 = {best['macro_f1']:.3f})\n\n")

    # Strategy justifications
    f.write("## Strategy Justifications\n\n")

    f.write("### 1. Max-Confidence (Baseline Ensemble)\n")
    f.write("For each sample, pick the prediction from whichever model has a higher max probability. "
            "Simple but ignores the full probability distribution.\n\n")

    f.write("### 2. Simple Average of Probabilities\n")
    f.write("Average the full 6-class probability distributions from both models before taking argmax. "
            "This uses information from all classes, not just the top prediction. "
            "When one model assigns moderate probability to a minority class and the other is uncertain, "
            "the average can surface minority predictions that max-confidence would miss.\n\n")

    f.write(f"### 3. Model-Weighted Average (LR={w_lr:.2f}, BERT={w_bert:.2f})\n")
    f.write(f"LR achieves a higher Macro F1 ({lr_macro:.3f} vs {bert_macro:.3f}), "
            "so we weight its probabilities proportionally higher. This gives the more accurate "
            "model more influence over the final prediction.\n\n")

    f.write("### 4. Class-Aware Ensemble\n")
    f.write("Each class gets a different LR/BERT weighting based on which model has higher F1 for that class. "
            "This trusts LR for minority humor classes (where it has non-zero recall due to balanced weights) "
            "and BERT for majority classes (where its higher accuracy helps).\n\n")

    f.write(f"### 5. Temperature-Scaled Ensemble (LR_t={lr_t}, BERT_t={bert_t})\n")
    f.write("DistilBERT is overconfident on majority classes — it assigns very high probability to `none`. "
            f"Applying a high temperature ({bert_t}) to BERT softens these overconfident predictions, "
            "creating more disagreement between models. This perturbation allows LR's minority-class "
            "signal to contribute more when BERT was overconfidently wrong.\n\n")

    f.write(f"### 6. Weighted + Temperature (LR_t={lr_t}, BERT_t={bert_t})\n")
    f.write("Combines model weighting (Strategy 3) with temperature scaling (Strategy 5) "
            "for both perturbation and accuracy-based weighting.\n\n")

    f.write("### 7. LR-Priority for Humor Classes\n")
    f.write("Key insight from per-class F1: BERT has **0 F1 on all four humor classes** "
            "(sarcasm, teasing, self-deprecating, pun). LR is the only model that detects humor at all. "
            "This strategy uses a simple rule: when LR predicts a humor class, trust it; "
            "when both predict none/other, defer to BERT (which has higher accuracy on majority classes). "
            "This directly addresses the class bias problem identified in error analysis.\n\n")

    f.write(f"### 8. LR-Priority + Confidence Threshold ({best_thresh:.2f})\n")
    f.write("Same as Strategy 7 but adds a confidence threshold: only trust LR's humor prediction "
            f"when its probability exceeds {best_thresh:.2f}. This filters out LR's false positive humor "
            "predictions (its main weakness) while preserving its true positive humor detections.\n\n")

    f.write(f"### 9. Asymmetric Weighted Average (LR={best_lr_w:.2f})\n")
    f.write(f"Instead of proportional F1-based weights (~0.52/0.48), aggressively upweight LR to {best_lr_w:.2f}. "
            "Since BERT contributes almost nothing for minority classes, giving LR dominant weight "
            "in the probability average can surface humor predictions that BERT would drown out.\n\n")

    f.write(f"### 10. Combined: LR-Priority + Temperature + Threshold\n")
    f.write(f"The most informed strategy. First, sharpen LR (temperature={combo_lr_t}) to make its humor "
            f"signals stronger, and soften BERT (temperature={combo_bert_t}) to reduce its overconfident "
            f"none predictions. Then apply LR-priority with threshold ({combo_thresh:.2f}): trust LR for "
            "humor when confident, otherwise average both scaled distributions. This combines perturbation "
            "(temperature), bias correction (LR-priority), and calibration (threshold).\n\n")

    # Final evaluation
    f.write("## Final Evaluation (Best Strategy)\n\n")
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

# Save errors
errors = [
    (dev_data[i], dev_labels[i], dev_ensemble_labels[i])
    for i in range(len(dev_labels))
    if dev_labels[i] != dev_ensemble_labels[i]
]

errors_path = RESULTS_DIR / "ensemble_tuned_dev_errors.md"
with open(errors_path, "w") as f:
    f.write("# Tuned Ensemble — Misclassified Examples\n\n")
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