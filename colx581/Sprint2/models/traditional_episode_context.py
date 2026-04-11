"""
Traditional Baseline Model (Sprint 2 - Context Version)
TF-IDF + Logistic Regression for Humor Classification

Feature:
    - speaker + prev_line + current_line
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
dev_path = os.path.join(DATA_DIR, "dev.json")


def load_data(filepath):
    with open(filepath, "r") as f:
        return json.load(f)


train_data = load_data(train_path)
dev_data   = load_data(dev_path)

print(f"Train size: {len(train_data)}")
print(f"Dev size: {len(dev_data)}")


########################### Step 2: BUILD CONTEXT ###########################

def add_prev_line(data):
    """
    Add previous utterance as context.
    """
    new_data = []

    prev_line = ""
    prev_episode = None

    for d in data:
        curr_episode = (d["season"], d["episode"])

        # reset context if new episode
        if curr_episode != prev_episode:
            prev_line = ""

        new_entry = d.copy()
        new_entry["prev_line"] = prev_line
        new_data.append(new_entry)

        prev_line = d["line"]
        prev_episode = curr_episode

    return new_data


train_data = add_prev_line(train_data)
dev_data   = add_prev_line(dev_data)


########################### Step 3: FEATURE EXTRACTION ###########################

def build_text(d):
    return d["speaker"] + " " + d["prev_line"] + " " + d["line"]


train_texts = [build_text(d) for d in train_data]
dev_texts   = [build_text(d) for d in dev_data]

train_labels = [d["annotation_tag"] for d in train_data]
dev_labels   = [d["annotation_tag"] for d in dev_data]


print("\nLabel distribution in train set:")
for tag, count in Counter(train_labels).most_common():
    print(f"{tag}: {count}")


vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    sublinear_tf=True,
    max_features=5000
)

X_train = vectorizer.fit_transform(train_texts)
X_dev   = vectorizer.transform(dev_texts)


########################### Step 4: MODEL TRAINING ###########################

C_values = [0.01, 0.1, 1.0, 10.0, 20, 30, 40, 50, 60, 70]

best_f1 = 0
best_C = None

for C in C_values:
    model = LogisticRegression(
        C=C,
        class_weight="balanced",
        max_iter=1000,
        random_state=581
    )

    model.fit(X_train, train_labels)
    preds = model.predict(X_dev)

    f1 = f1_score(dev_labels, preds, average="macro", zero_division=0)
    print(f"C={C}, Macro F1={f1:.3f}")

    if f1 > best_f1:
        best_f1 = f1
        best_C = C

print(f"\nBest C: {best_C}, F1: {best_f1:.3f}")

model = LogisticRegression(
    C=best_C,
    class_weight="balanced",
    max_iter=1000,
    random_state=581
)

model.fit(X_train, train_labels)

########################### Step 5: EVALUATION ###########################

dev_preds = model.predict(X_dev)

macro_f1 = f1_score(dev_labels, dev_preds, average="macro", zero_division=0)

print("\n" + "="*60)
print("Evaluation on dev dataset (with Context)")
print("="*60)
print(f"Macro F1: {macro_f1:.3f}\n")

report = classification_report(dev_labels, dev_preds, digits=3, zero_division=0)
print(report)

labels_order = sorted(set(train_labels + dev_labels))
cm = confusion_matrix(dev_labels, dev_preds, labels=labels_order)

print("Confusion Matrix:")
print("Labels:", labels_order)
print(cm)


########################### Step 6: SAVE RESULTS ###########################

os.makedirs(RESULTS_DIR, exist_ok=True)

results_path = os.path.join(RESULTS_DIR, "traditional_baseline_episode_context_results.md")

with open(results_path, "w") as f:
    f.write("# Traditional Baseline (speaker + prev_line + line)\n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n\n")

    f.write(f"**Macro F1: {macro_f1:.3f}**\n\n")

    f.write("```text\n")
    f.write(report)
    f.write("```\n\n")