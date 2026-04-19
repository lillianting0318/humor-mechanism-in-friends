"""
Traditional Baseline Model (episode version TF-IDF(spearker) + Mpnet embedding(line+prev_line) + POS numeric features + LR
TF-IDF + MPNet embeddings + Logistic Regression for Humor Mechanism Classification
    - Feature: speaker, word-level TF-IDF, line + prev_line, sentence embedding, MPNet
    - Model: Logistic Regression, class_weight='balanced'
"""

import os
import json
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score, confusion_matrix
from sentence_transformers import SentenceTransformer
from scipy.sparse import csr_matrix, hstack


########################### Step 1: DATA LOADING ###########################

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data/data_split_by_episode/pos_augmented")
RESULTS_DIR = os.path.join(PROJECT_DIR, "results", "traditional_baseline")

train_path = os.path.join(DATA_DIR, "train_pos.json")
dev_path = os.path.join(DATA_DIR, "dev_pos.json")

def load_data(filepath):
    with open(filepath, "r") as f:
        return json.load(f)

train_data = load_data(train_path)
dev_data = load_data(dev_path)

print(f"Train size: {len(train_data)}")
print(f"Dev size: {len(dev_data)}")

########################### Step 2: BUILD CONTEXT ###########################

def add_prev_line(data):
    """
    Add previous utterance as context.
    Assumes data is sorted by (season, episode, utterance order).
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
dev_data = add_prev_line(dev_data)

########################### Step 3: FEATURE EXTRACTION ###########################

train_labels = [d["annotation_tag"] for d in train_data]
dev_labels = [d["annotation_tag"] for d in dev_data]

# TF-IDF branch: speaker + current line
train_tfidf_texts = [d["speaker"] for d in train_data]
dev_tfidf_texts = [d["speaker"] for d in dev_data]

# MPNet branch: prev_line + current line
train_embed_texts = [d["prev_line"] + " " + d["line"] for d in train_data]
dev_embed_texts = [d["prev_line"] + " " + d["line"] for d in dev_data]

print("\nLabel distribution in train set:")
for tag, count in Counter(train_labels).most_common():
    print(f"{tag}: {count}")

# TF-IDF for speaker + line
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    sublinear_tf=True,
    max_features=5000
)

X_train_tfidf = vectorizer.fit_transform(train_tfidf_texts)
X_dev_tfidf = vectorizer.transform(dev_tfidf_texts)

# MPNet for contextual semantic representation
encoder = SentenceTransformer("all-mpnet-base-v2")
train_embeddings = encoder.encode(train_embed_texts, 
                                  show_progress_bar=True, 
                                  normalize_embeddings=True)

dev_embeddings = encoder.encode(dev_embed_texts, 
                                show_progress_bar=True, 
                                normalize_embeddings=True)

X_train_emb = csr_matrix(train_embeddings)
X_dev_emb = csr_matrix(dev_embeddings)

pos_feature = [
    "NOUN_ratio",
    "VERB_ratio",
    "PRON_ratio",
    "ADJ_ratio",
    "ADV_ratio",
    "INTJ_ratio",
    "AUX_ratio",
    "PUNCT_ratio",
    "token_count",
    "question_mark",
    "exclamation_mark",
    "first_person_ratio",
    "second_person_ratio",
]

X_train_pos = csr_matrix([[d[t] for t in pos_feature] for d in train_data])
X_dev_pos = csr_matrix([[d[t] for t in pos_feature] for d in dev_data])

# Combine sparse + dense features
X_train = hstack([X_train_tfidf, X_train_emb, X_train_pos])
X_dev = hstack([X_dev_tfidf, X_dev_emb, X_dev_pos])

########################### Step 4: HYPERPARAMETER TUNING & MODEL TRAINING ###########################

def search_best_c(X_train, train_labels, X_dev, dev_labels, C_values):
    results = []

    for C in C_values:
        model = LogisticRegression(
            C=C,
            class_weight="balanced",
            max_iter=3000,
            random_state=581
        )
        model.fit(X_train, train_labels)
        dev_preds = model.predict(X_dev)

        macro_f1 = f1_score(dev_labels, dev_preds, average="macro", zero_division=0)
        results.append((C, macro_f1))

        print(f"C={C:<5} Macro F1={macro_f1:.3f}")

    best_C, best_f1 = max(results, key=lambda x: x[1])
    return best_C, best_f1, results


coarse_C_values = [0.01, 0.03, 0.05, 0.1, 0.3, 0.5, 1.0, 3.0, 5.0, 10.0]
print("\n" + "=" * 60)
print("Coarse Search")
print("=" * 60)

best_coarse_C, best_coarse_f1, coarse_results = search_best_c(
    X_train, train_labels, X_dev, dev_labels, coarse_C_values
)

print(f"\nBest coarse C = {best_coarse_C}")
print(f"Best coarse Macro F1 = {best_coarse_f1:.3f}")

def get_fine_grid(best_c):
    if best_c <= 0.03:
        return [0.01, 0.02, 0.03, 0.05, 0.08]

    elif best_c <= 0.05:
        return [0.02, 0.03, 0.05, 0.08, 0.1]

    elif best_c <= 0.1:
        return [0.05, 0.08, 0.1, 0.15, 0.2, 0.3]

    elif best_c <= 0.3:
        return [0.1, 0.15, 0.2, 0.3, 0.4, 0.5]

    elif best_c <= 0.5:
        return [0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]

    elif best_c <= 1.0:
        return [0.5, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0]

    elif best_c <= 3.0:
        return [1.0, 1.5, 2.0, 3.0, 4.0, 5.0]

    elif best_c <= 5.0:
        return [2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]

    else:
        return [5.0, 8.0, 10.0, 15.0, 20.0]

fine_C_values = get_fine_grid(best_coarse_C)

print("\n" + "=" * 60)
print("Fine Search")
print("=" * 60)

best_C, best_f1, fine_results = search_best_c(
    X_train, train_labels, X_dev, dev_labels, fine_C_values
)

print("\nBest result")
print(f"Best C = {best_C}")
print(f"Best Macro F1 = {best_f1:.3f}")

best_model = LogisticRegression(
    C=best_C,
    class_weight="balanced",
    max_iter=3000,
    random_state=581
)
best_model.fit(X_train, train_labels)
best_preds = best_model.predict(X_dev)
best_report = classification_report(dev_labels, best_preds, digits=3, zero_division=0)

########################### Step 5: EVALUATION ###########################
# Primary metric: macro F1
# Weights all classes equally
# Print F1 for each class to check which classes are hardest

dev_preds = best_model.predict(X_dev)

macro_f1 = f1_score(dev_labels, dev_preds, average="macro", zero_division=0)

report = classification_report(dev_labels, dev_preds, digits=3, zero_division=0)
print("\n" + "="*60)
print("Evaluation on dev dataset")
print("="*60)
print(f"Macro F1: {macro_f1:.3f}\n")
print(report)

labels_order = sorted(set(train_labels + dev_labels))
cm = confusion_matrix(dev_labels, dev_preds, labels=labels_order)

print("Confusion Matrix:")
print("Labels:", labels_order)
print(cm)

# save evaluation result
os.makedirs(RESULTS_DIR, exist_ok=True)
results_path = os.path.join(RESULTS_DIR, "traditional_episode_context_embedding_pos_results.md")

with open(results_path, "w") as f:
    f.write(f"# Traditional (episode version, TF-IDF (speaker) + MPNet embeddings (prev_line + line) + POS numeric features + LR, best C={best_C}) \n\n")
    f.write(f"- Train size: {len(train_data)}\n")
    f.write(f"- Dev size: {len(dev_data)}\n")
    f.write("- Features: speaker (TF-IDF) + current line + previous line (MPNet embedding) + POS numeric features \n")
    f.write("- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)\n")
    f.write(f"- Classifier: Logistic Regression (C={best_C}, class_weight='balanced')\n\n")

    f.write("## Hyperparameter Tuning (C)\n\n")

    f.write("### Coarse Search\n\n")
    f.write("| C | Macro F1 |\n|---|---|\n")
    for C, f1 in coarse_results:
        f.write(f"| {C} | {f1:.3f} |\n")

    f.write(f"\nBest coarse C: {best_coarse_C}\n\n")

    f.write("### Fine Search\n\n")
    f.write("| C | Macro F1 |\n|---|---|\n")
    for C, f1 in fine_results:
        f.write(f"| {C} | {f1:.3f} |\n")

    f.write(f"\nBest final C: {best_C}\n\n")

    f.write("## Label Distribution in Train Dataset\n\n")
    total = len(train_labels)
    f.write(f"\nTotal samples: {total}\n")
    f.write("| Tag | Count | Percentage |\n|---|---|---|\n")
    for tag, count in Counter(train_labels).most_common():
        pct = count / total * 100
        f.write(f"| {tag} | {count} | {pct:.1f}% |\n")

    f.write("\n## Evaluation on Dev Dataset\n\n")
    f.write(f"**Macro F1: {macro_f1:.4f}**\n\n")

    f.write("```text\n")
    f.write(report)
    f.write("```\n\n")

########################### Step 6: ERROR OUTPUT ###########################
# Print some misclassified examples for simple error analysis.

print("\n" + "="*60)
print("Misclassified Examples (first 20)")
print("="*60)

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

errors_path = os.path.join(RESULTS_DIR, "traditional_episode_context_embedding_pos_errors.md")
with open(errors_path, "w") as f:
    f.write("# Traditional — Misclassified Examples (episode version, TF-IDF (speaker) + MPNet embeddings (prev_line + line) + POS numeric features + LR, best C={best_C}) \n\n")
    f.write("=" *80 +"\n\n")
    f.write(f"Total errors: {len(errors)} / {len(dev_labels)}\n\n")
    for entry, true_label, pred_label in errors:
        f.write(f"Speaker: {entry['speaker']}\n\n")
        f.write(f"Line: {entry['line']}\n\n")
        f.write(f"True label: {true_label}\n\n")
        f.write(f"Predicted: {pred_label}\n\n")
        f.write("-" * 50 + "\n\n")
