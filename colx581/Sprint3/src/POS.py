import spacy
import pandas as pd
from collections import Counter
from pathlib import Path
import json

# load model
nlp = spacy.load("en_core_web_sm")

# paths
BASE_DIR = Path("Humor_Mechanism_in_Friends/colx581/Sprint3/data/")

train_path = BASE_DIR / "train.json"
dev_path   = BASE_DIR / "dev.json"
test_path  = BASE_DIR / "test.json"

# load datasets
train_df = pd.read_json(train_path)
dev_df   = pd.read_json(dev_path)
test_df  = pd.read_json(test_path)

print("Loaded datasets")

# POS feature extraction
def extract_pos_features(text):
    doc = nlp(text)

    pos_counts = Counter([token.pos_ for token in doc])
    tokens = [token.text.lower() for token in doc]
    total = len(tokens)

    if total == 0:
        return {
            "NOUN_ratio": 0,
            "VERB_ratio": 0,
            "PRON_ratio": 0,
            "ADJ_ratio": 0,
            "ADV_ratio": 0,
            "INTJ_ratio": 0,
            "AUX_ratio": 0,
            "PUNCT_ratio": 0,
            "token_count": 0,
            "question_mark": 0,
            "exclamation_mark": 0,
            "first_person_ratio": 0,
            "second_person_ratio": 0,
        }

    # POS ratios
    noun_ratio = pos_counts["NOUN"] / total
    verb_ratio = pos_counts["VERB"] / total
    pron_ratio = pos_counts["PRON"] / total
    adj_ratio = pos_counts["ADJ"] / total
    adv_ratio = pos_counts["ADV"] / total
    intj_ratio = pos_counts["INTJ"] / total
    aux_ratio = pos_counts["AUX"] / total
    punct_ratio = pos_counts["PUNCT"] / total

    # simple style features
    question_mark = 1 if "?" in text else 0
    exclamation_mark = 1 if "!" in text else 0

    # pronoun-based features
    first_person_words = {"i", "me", "my", "mine", "myself"}
    second_person_words = {"you", "your", "yours", "yourself"}

    first_person_count = sum(1 for t in tokens if t in first_person_words)
    second_person_count = sum(1 for t in tokens if t in second_person_words)

    first_person_ratio = first_person_count / total
    second_person_ratio = second_person_count / total

    return {
        "NOUN_ratio": noun_ratio,
        "VERB_ratio": verb_ratio,
        "PRON_ratio": pron_ratio,
        "ADJ_ratio": adj_ratio,
        "ADV_ratio": adv_ratio,
        "INTJ_ratio": intj_ratio,
        "AUX_ratio": aux_ratio,
        "PUNCT_ratio": punct_ratio,
        "token_count": total,
        "question_mark": question_mark,
        "exclamation_mark": exclamation_mark,
        "first_person_ratio": first_person_ratio,
        "second_person_ratio": second_person_ratio,
    }

# Apply to all datasets
def add_pos_features(df):
    pos_features_list = []

    for text in df["line"].fillna(""):
        pos_features_list.append(extract_pos_features(text))

    pos_df = pd.DataFrame(pos_features_list)
    df = pd.concat([df.reset_index(drop=True), pos_df], axis=1)
    return df

print("Processing train...")
train_df = add_pos_features(train_df)

print("Processing dev...")
dev_df = add_pos_features(dev_df)

print("Processing test...")
test_df = add_pos_features(test_df)

# save
output_dir = BASE_DIR / "pos_augmented"
output_dir.mkdir(parents=True, exist_ok=True)

train_df.to_json(output_dir / "train_pos.json", orient="records", indent=2)
dev_df.to_json(output_dir / "dev_pos.json", orient="records", indent=2)
test_df.to_json(output_dir / "test_pos.json", orient="records", indent=2)

print("Saved POS-augmented datasets to:", output_dir)