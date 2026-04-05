"""
Tests all combinations of features and C values to find the best config for traditional baseline model.

Ablation dimensions:
    1. Feature combinations: line only / speaker+line / line+char / speaker+line+char
    2. C values: 0.01, 0.1, 1.0, 10.0, 50.0, 100.0

Output: ablation_results.md: full results table + best config summary
"""

import os
import json
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from scipy.sparse import hstack

########################### Step 1: DATA LOADING ###########################
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data")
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

train_texts = [d["line"] for d in train_data]
dev_texts = [d["line"] for d in dev_data]
train_speakers = [d["speaker"] for d in train_data]
dev_speakers = [d["speaker"] for d in dev_data]
train_labels = [d["annotation_tag"] for d in train_data]
dev_labels = [d["annotation_tag"] for d in dev_data]

print("\nLabel distribution in train set:")
for tag, count in Counter(train_labels).most_common():
    print(f"  {tag}: {count}")

########################### Step 2: ABLATION CONFIGS ###########################

# Feature combinations to test
# (name, use_speaker, use_char_ngram)
feature_configs = [
    ("line only",                   False, False),
    ("speaker + line",              True,  False),
    ("line + char ngram",           False, True),
    ("speaker + line + char ngram", True,  True),
]

# C values to test (standard candidates for LR regularization)
C_values = [0.01, 0.1, 1.0, 10.0, 50.0, 100.0]

########################### Step 3: RUN ALL COMBINATIONS ###########################

results = []

for feat_name, use_speaker, use_char in feature_configs:
    for C in C_values:

        # Build input texts (with or without speaker)
        texts_train = [spk + " " + line if use_speaker else line
                       for spk, line in zip(train_speakers, train_texts)]
        texts_dev = [spk + " " + line if use_speaker else line
                       for spk, line in zip(dev_speakers, dev_texts)]

        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), # single words and two-word phrases
            sublinear_tf=True,  # log-scale frequency, fairer across short and long lines
            max_features=5000   # vocabulary cap
        )
        X_train = vectorizer.fit_transform(texts_train)
        X_dev = vectorizer.transform(texts_dev)

        if use_char:
            char_vec = TfidfVectorizer(
                analyzer='char_wb', # respects word boundaries
                ngram_range=(3, 5), # captures contractions
                sublinear_tf=True,
                max_features=3000
            )
            char_texts_train = train_texts
            char_texts_dev = dev_texts
            X_train = hstack([X_train, char_vec.fit_transform(char_texts_train)])
            X_dev = hstack([X_dev,   char_vec.transform(char_texts_dev)]) 

        # Train model
        model = LogisticRegression(
            C=C,
            class_weight="balanced",
            max_iter=1000,
            random_state=581
        )
        model.fit(X_train, train_labels)

        # Evaluate
        preds = model.predict(X_dev)
        macro_f1 = f1_score(dev_labels, preds, average="macro", zero_division=0)
        results.append((feat_name, C, macro_f1))

########################### Step 4: PRINT AND SAVE RESULTS ###########################

# Find best config
best_f1 = max(r[2] for r in results)
best_config = [(f, c, f1) for f, c, f1 in results if f1 == best_f1][0]

header = f"{'Features':<35} {'C':>6} {'Macro F1':>10}"
divider = "-" * 60

print("\n" + "-"*60)
print("Ablation Results")
print("-"*55)
print(header)
print(divider)
for feat_name, C, f1 in results:
    print(f"{feat_name:<35} {C:>6} {f1:>10.3f}")

print(f"\nBest config: features = {best_config[0]}, C={best_config[1]}, Macro F1={best_config[2]:.3f}")

# Save to file
os.makedirs(RESULTS_DIR, exist_ok=True)
results_path = os.path.join(RESULTS_DIR, "ablation_results.md")

with open(results_path, "w") as f:
    f.write("# Ablation Study with Traditional Baseline\n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n\n")
    f.write("| Features | C | Macro F1 |\n")
    f.write("|---|---|---|\n")
    for feat_name, C, f1 in results:
        f.write(f"| {feat_name} | {C} | {f1:.3f} |\n")
    
    f.write(f"\n**Best config:** features = `{best_config[0]}`, C=`{best_config[1]}`, Macro F1=`{best_config[2]:.3f}`\n")
