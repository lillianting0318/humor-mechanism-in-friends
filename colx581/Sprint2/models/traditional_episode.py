"""
Traditional Baseline Model (episode version, Ablation Best Config)
TF-IDF + Logistic Regression for Humor Mechanism Classification

Best config from ablation (ablation.py):
    - Feature: speaker + line, word-level TF-IDF
    - Model: Logistic Regression, C=50, class_weight='balanced'

Ablation finding: speaker + line with C=50 outperforms line only.
"""

import os
import json
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score, confusion_matrix


########################### Step 1: DATA LOADING ###########################

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data/data_split_by_episode")
RESULTS_DIR = os.path.join(PROJECT_DIR, "results", "traditional_baseline")

train_path = os.path.join(DATA_DIR, "train.json")
dev_path   = os.path.join(DATA_DIR, "dev.json")

def load_data(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

train_data = load_data(train_path)
dev_data   = load_data(dev_path)

print(f"Train size: {len(train_data)}")
print(f"Dev size: {len(dev_data)}")

########################### Step 2: FEATURE EXTRACTION ###########################

# Feature: speaker + line, word-level TF-IDF
# Ablation showed speaker prefix helps the model learn speaker-specific
# Best performance achieved at C=50 (confirmed by extended C search up to 100.0)

train_speakers = [d["speaker"] for d in train_data]
dev_speakers = [d["speaker"] for d in dev_data]
train_labels = [d["annotation_tag"] for d in train_data]
dev_labels = [d["annotation_tag"] for d in dev_data]

train_texts = [spk + " " + d["line"] for spk, d in zip(train_speakers, train_data)]
dev_texts = [spk + " " + d["line"] for spk, d in zip(dev_speakers, dev_data)]

print("\nLabel distribution in train set:")
for tag, count in Counter(train_labels).most_common():
    print(f"  {tag}: {count}")

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),     # captures single words and two-word phrases
    sublinear_tf=True,      # log-scale frequency, fairer across short and long lines
    max_features=5000       # vocabulary size cap
)

X_train = vectorizer.fit_transform(train_texts)
X_dev = vectorizer.transform(dev_texts)

########################### Step 3: MODEL TRAINING ###########################

# C=50: stronger regularization, confirmed as true optimum from ablation
# class_weight='balanced': upweights minor classes automatically
model = LogisticRegression(
    C=50,
    class_weight="balanced",
    max_iter=1000,
    random_state=581
)

model.fit(X_train, train_labels)

########################### Step 4: EVALUATION ###########################
# Primary metric: macro F1
# Weights all classes equally
# Print F1 for each class to check which classes are hardest

dev_preds = model.predict(X_dev)

macro_f1 = f1_score(dev_labels, dev_preds, average="macro", zero_division=0)

report = classification_report(dev_labels, dev_preds, digits=3, zero_division=0)
print("\n" + "-"*60)
print("Evaluation on dev dataset")
print("-"*60)
print(f"Macro F1: {macro_f1:.3f}\n")
print(report)

labels_order = sorted(set(train_labels + dev_labels))
cm = confusion_matrix(dev_labels, dev_preds, labels=labels_order)

print("Confusion Matrix:")
print("Labels:", labels_order)
print(cm)

# save evaluation result
os.makedirs(RESULTS_DIR, exist_ok=True)
results_path = os.path.join(RESULTS_DIR, "traditional_episode_results.md")

with open(results_path, "w") as f:
    f.write("# Traditional Baseline (episode version, speaker + line, word TF-IDF, C=50)\n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n\n")

    f.write("## Label Distribution in Train Dataset\n\n")
    f.write("| Tag | Count |\n|---|---|\n")
    for tag, count in Counter(train_labels).most_common():
        f.write(f"| {tag} | {count} |\n")

    f.write("\n## Evaluation on Dev Dataset\n\n")
    f.write(f"**Macro F1: {macro_f1:.3f}**\n\n")

    f.write("```text\n")
    f.write(report)
    f.write("```\n\n")

    f.write("## Confusion Matrix (rows=true, cols=predicted)\n\n")
    f.write(f"Labels: {labels_order}\n\n")
    f.write("```text\n")
    f.write(str(cm) + "\n")
    f.write("```\n")

########################### Step 5: ERROR OUTPUT ###########################
# Prints misclassified examples for qualitative analysis.

print("\n" + "-"*60)
print("Misclassified Examples (first 20)")
print("-"*60)

errors = [
    (dev_data[i], dev_labels[i], dev_preds[i])
    for i in range(len(dev_labels))
    if dev_labels[i] != dev_preds[i]
]

print(f"Total errors: {len(errors)} / {len(dev_labels)}\n")

for entry, true_label, pred_label in errors[:20]:
    print(f"Speaker: {entry['speaker']}")
    print(f"Line: {entry['line']}")
    print(f"True label: {true_label}")
    print(f"Predicted: {pred_label}")

errors_path = os.path.join(RESULTS_DIR, "traditional_episode_errors.md")
with open(errors_path, "w") as f:
    f.write("# Traditional Baseline — Misclassified Examples\n\n")
    f.write(f"Total errors: {len(errors)} / {len(dev_labels)}\n\n")
    for entry, true_label, pred_label in errors:
        f.write(f"Speaker: {entry['speaker']}\n\n")
        f.write(f"Line: {entry['line']}\n\n")
        f.write(f"True label: {true_label}\n\n")
        f.write(f"Predicted: {pred_label}\n\n")
        f.write("-" * 50 + "\n\n")
