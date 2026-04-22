from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path("/Users/lillianting/Documents/MDSCL/Humor_Mechanism_in_Friends")
PSEUDO_PATH = PROJECT_ROOT / "colx581" / "Sprint4" / "data" / "bootstrap" / "pseudo_labeled_400.json"

def main():
    with open(PSEUDO_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)

    print("=" * 60)
    print(f"Loaded pseudo-labeled samples: {len(df)}")
    print("=" * 60)

    print("\nLabel distribution:")
    label_counts = df["annotation_tag"].value_counts(dropna=False)
    label_props = df["annotation_tag"].value_counts(normalize=True, dropna=False) * 100
    summary = pd.DataFrame({
        "count": label_counts,
        "percent": label_props.round(2)
    })
    print(summary)

    print("\nConfidence summary:")
    print(df["confidence"].describe())

    print("\nLow-confidence samples (< 0.60):")
    low_conf = df[df["confidence"] < 0.60][
        ["season", "episode", "speaker", "line", "annotation_tag", "confidence"]
    ]
    print(low_conf.head(20).to_string(index=False))

    print("\nMedium-confidence samples (0.60 ~ 0.80):")
    med_conf = df[(df["confidence"] >= 0.60) & (df["confidence"] < 0.80)][
        ["season", "episode", "speaker", "line", "annotation_tag", "confidence"]
    ]
    print(med_conf.head(20).to_string(index=False))

if __name__ == "__main__":
    main()