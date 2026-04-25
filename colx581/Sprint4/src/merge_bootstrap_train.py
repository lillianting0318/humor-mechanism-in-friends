from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path("/Users/lillianting/Documents/MDSCL/Humor_Mechanism_in_Friends")

TRAIN_PATH = PROJECT_ROOT / "colx581" / "Sprint2" / "data" / "train.json"
DEV_PATH = PROJECT_ROOT / "colx581" / "Sprint2" / "data" / "dev.json"
TEST_PATH = PROJECT_ROOT / "colx581" / "Sprint2" / "data" / "test.json"
PSEUDO_PATH = PROJECT_ROOT / "colx581" / "Sprint4" / "data" / "bootstrap" / "pseudo_labeled_400.json"

OUT_DIR = PROJECT_ROOT / "colx581" / "Sprint4" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

KEEP_COLS = [
    "season",
    "episode",
    "title",
    "speaker",
    "line",
    "prev_speaker",
    "next_speaker",
    "annotation_tag",
    "annotation_note",
]

def load_json_df(path: Path) -> pd.DataFrame:
    return pd.read_json(path)

def ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in KEEP_COLS:
        if col not in df.columns:
            df[col] = None
    return df

def make_key(df: pd.DataFrame) -> pd.Series:
    return (
        df["season"].astype(str).fillna("") + " ||| " +
        df["episode"].astype(str).fillna("") + " ||| " +
        df["speaker"].astype(str).fillna("") + " ||| " +
        df["line"].astype(str).fillna("")
    )

def save_json(df: pd.DataFrame, out_path: Path):
    df.to_json(out_path, orient="records", indent=2, force_ascii=False)

def main():
    train_df = load_json_df(TRAIN_PATH)
    dev_df = load_json_df(DEV_PATH)
    test_df = load_json_df(TEST_PATH)
    pseudo_df_full = load_json_df(PSEUDO_PATH)

    train_df = ensure_columns(train_df)
    dev_df = ensure_columns(dev_df)
    test_df = ensure_columns(test_df)
    pseudo_df_full = ensure_columns(pseudo_df_full)

    # Deduplicate against train/dev/test
    existing_df = pd.concat([train_df, dev_df, test_df], ignore_index=True)
    existing_keys = set(make_key(existing_df))

    pseudo_keys = make_key(pseudo_df_full)
    pseudo_unique = pseudo_df_full.loc[~pseudo_keys.isin(existing_keys)].copy()

    print("=" * 60)
    print(f"Original train size: {len(train_df)}")
    print(f"Pseudo-labeled size (raw): {len(pseudo_df_full)}")
    print(f"Pseudo-labeled size (after dedup): {len(pseudo_unique)}")
    print("=" * 60)

    # All
    train_bootstrap_all = pd.concat(
        [train_df[KEEP_COLS], pseudo_unique[KEEP_COLS]],
        ignore_index=True
    )
    out_all = OUT_DIR / "train_bootstrap_all.json"
    save_json(train_bootstrap_all, out_all)
    print(f"\nSaved: {out_all}")
    print(f"Size: {len(train_bootstrap_all)}")

    # confidence >= 0.60
    if "confidence" not in pseudo_df_full.columns:
        raise ValueError("Pseudo file must contain 'confidence' column.")

    pseudo_unique_full = pseudo_df_full.loc[pseudo_unique.index].copy()

    pseudo_conf60 = pseudo_unique_full[pseudo_unique_full["confidence"] >= 0.60].copy()
    pseudo_conf60 = ensure_columns(pseudo_conf60)

    train_bootstrap_conf60 = pd.concat(
        [train_df[KEEP_COLS], pseudo_conf60[KEEP_COLS]],
        ignore_index=True
    )
    out_conf60 = OUT_DIR / "train_bootstrap_conf60.json"
    save_json(train_bootstrap_conf60, out_conf60)
    print(f"\nSaved: {out_conf60}")
    print(f"Size: {len(train_bootstrap_conf60)}")
    print(f"Added pseudo samples (conf>=0.60): {len(pseudo_conf60)}")

    # confidence >= 0.80
    pseudo_conf80 = pseudo_unique_full[pseudo_unique_full["confidence"] >= 0.80].copy()
    pseudo_conf80 = ensure_columns(pseudo_conf80)

    train_bootstrap_conf80 = pd.concat(
        [train_df[KEEP_COLS], pseudo_conf80[KEEP_COLS]],
        ignore_index=True
    )
    out_conf80 = OUT_DIR / "train_bootstrap_conf80.json"
    save_json(train_bootstrap_conf80, out_conf80)
    print(f"\nSaved: {out_conf80}")
    print(f"Size: {len(train_bootstrap_conf80)}")
    print(f"Added pseudo samples (conf>=0.80): {len(pseudo_conf80)}")

if __name__ == "__main__":
    main()