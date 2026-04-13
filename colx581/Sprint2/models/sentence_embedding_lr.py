import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score, roc_auc_score
import numpy as np
import json
import random

from pathlib import Path

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path(__file__).resolve().parent
SPLIT_DIR = BASE_DIR.parent / "data_split_by_episode"
train_path = SPLIT_DIR / "train.json"
dev_path = SPLIT_DIR / "dev.json"
test_path = SPLIT_DIR / "test.json"

TEXT_COL = "line"
LABEL_COL = "annotation_tag"

# ======== Load data ========
train_df = pd.read_json(train_path)
dev_df = pd.read_json(dev_path)
test_df = pd.read_json(test_path)
print("Loading train from:", train_path)
print("Loading dev from:", dev_path)
print("Loading test from:", test_path)
print("Available columns:", train_df.columns.tolist())

# ======== Model ========
print("Loading Sentence-BERT...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# ======== Encode ========
def encode_text(df):
    texts = df[TEXT_COL].fillna("").tolist()
    return model.encode(texts, show_progress_bar=True)

X_train = encode_text(train_df)
X_dev   = encode_text(dev_df)
X_test  = encode_text(test_df)

y_train = train_df[LABEL_COL].values
y_dev   = dev_df[LABEL_COL].values
y_test  = test_df[LABEL_COL].values

# ======== Classifier ========
clf = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=SEED)
clf.fit(X_train, y_train)

# ======== Evaluate ========
def evaluate(name, X, y):
    preds = clf.predict(X)
    probs = clf.predict_proba(X)
    macro_f1 = f1_score(y, preds, average="macro")
    weighted_f1 = f1_score(y, preds, average="weighted")

    metrics = {
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
    }

    try:
        metrics["macro_auc_ovr"] = float(
            roc_auc_score(y, probs, multi_class="ovr", average="macro", labels=clf.classes_)
        )
    except ValueError:
        metrics["macro_auc_ovr"] = float("nan")

    print("\n" + "="*50)
    print(f"{name} RESULTS")
    print("="*50)
    print(f"Macro F1:    {macro_f1:.3f}")
    print(f"Weighted F1: {weighted_f1:.3f}")
    print(f"Macro AUC:   {metrics['macro_auc_ovr']:.3f}")
    print("\nClassification Report:")
    print(classification_report(y, preds))

    return preds, probs, metrics

results_dir = BASE_DIR.parent / "results" / "sentence_embedding_lr_episode"
results_dir.mkdir(parents=True, exist_ok=True)

dev_preds, dev_probs, dev_metrics = evaluate("DEV", X_dev, y_dev)
test_preds, test_probs, test_metrics = evaluate("TEST", X_test, y_test)

with open(results_dir / "dev_results.json", "w") as f:
    json.dump(dev_metrics, f, indent=4)

with open(results_dir / "test_results.json", "w") as f:
    json.dump(test_metrics, f, indent=4)

def build_prediction_records(df, preds, probs):
    records = []
    for i, row in df.reset_index(drop=True).iterrows():
        records.append({
            "season": int(row["season"]),
            "episode": int(row["episode"]),
            "speaker": row["speaker"],
            "line": row["line"],
            "gold_label": row["annotation_tag"],
            "pred_label": preds[i],
            "probs": probs[i].tolist(),
            "classes": clf.classes_.tolist(),
        })
    return records

with open(results_dir / "dev_predictions.json", "w") as f:
    json.dump(build_prediction_records(dev_df, dev_preds, dev_probs), f, indent=4)

with open(results_dir / "test_predictions.json", "w") as f:
    json.dump(build_prediction_records(test_df, test_preds, test_probs), f, indent=4)