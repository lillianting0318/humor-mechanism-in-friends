import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BASE_TRAIN_PATH = PROJECT_ROOT / "colx581/Sprint4/data/train_bootstrap_all.json"
AL_DIR = PROJECT_ROOT / "colx581/Sprint4/data/active_learning"

with open(BASE_TRAIN_PATH) as f:
    base_train = json.load(f)

splits = ["5pct", "10pct", "15pct", "20pct"]

for split in splits:
    with open(AL_DIR / f"reannotated_{split}.json") as f:
        al_data = json.load(f)

    # Build a set of (season, episode, speaker, line) to identify duplicates
    al_keys = {
        (item["season"], item["episode"], item["speaker"], item["line"])
        for item in al_data
    }

    # Remove pseudo-labeled versions of the same examples from base train
    filtered_base = [
        item for item in base_train
        if (item["season"], item["episode"], item["speaker"], item["line"]) not in al_keys
    ]

    cleaned_al = []
    for item in al_data:
        cleaned_al.append({
            k: v for k, v in item.items()
            if k not in ["probs", "confidence", "al_score"]
        } | {"annotation_note": "manually annotated"})

    merged = filtered_base + cleaned_al
    out_path = AL_DIR / f"train_al_{split}.json"
    with open(out_path, "w") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
    print(f"{split}: {len(filtered_base)} base + {len(cleaned_al)} AL = {len(merged)} total")