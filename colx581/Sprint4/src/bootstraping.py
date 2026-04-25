import json
import random
from pathlib import Path

# ========= PATHS =========
base_dir = Path("Humor_Mechanism_in_Friends")

corpus_path = base_dir / "data/corpus/friends_corpus.json"
annotated_path = base_dir / "data/annotations/friends_annotated.json"

output_path = base_dir / "colx581/Sprint4/data/friends_bootstrap_sample.json"

# ========= LOAD FILES =========
with open(corpus_path, "r", encoding="utf-8") as f:
    corpus = json.load(f)

with open(annotated_path, "r", encoding="utf-8") as f:
    annotated = json.load(f)

# ========= BUILD UNIQUE KEY =========
def make_key(x):
    return (
        x["season"],
        x["episode"],
        x["speaker"].strip(),
        x["line"].strip()
    )

# ========= REMOVE ALREADY ANNOTATED =========
annotated_keys = set(make_key(x) for x in annotated)

unlabeled_pool = [
    row for row in corpus
    if make_key(row) not in annotated_keys
]

print(f"Total corpus rows      : {len(corpus)}")
print(f"Annotated rows         : {len(annotated)}")
print(f"Remaining unlabeled    : {len(unlabeled_pool)}")

# ========= RANDOM SAMPLE 400 =========
random.seed(42)

sample_size = 400
sampled_400 = random.sample(unlabeled_pool, sample_size)

# ========= SAVE =========
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(sampled_400, f, indent=2, ensure_ascii=False)

print(f"Saved {sample_size} rows to:")
print(output_path)