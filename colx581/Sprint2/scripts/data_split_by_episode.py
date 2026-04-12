import json
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split


def split_data_episode_level(
    df: pd.DataFrame,
    dev_size: float = 0.125,
    test_size: float = 0.125,
    random_state: int = 42,
    verbose: bool = True
):
    required_cols = {"season", "episode"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if dev_size <= 0 or test_size <= 0 or (dev_size + test_size) >= 1:
        raise ValueError("dev_size and test_size must be > 0 and dev_size + test_size must be < 1.")

    episode_df = (
        df[["season", "episode"]]
        .drop_duplicates()
        .sort_values(["season", "episode"])
        .reset_index(drop=True)
    )

    n_episodes = len(episode_df)
    if n_episodes < 3:
        raise ValueError("Need at least 3 episodes to create train/dev/test splits.")

    train_eps, temp_eps = train_test_split(
        episode_df,
        test_size=(dev_size + test_size),
        random_state=random_state,
        shuffle=True
    )

    rel_test_size = test_size / (dev_size + test_size)
    dev_eps, test_eps = train_test_split(
        temp_eps,
        test_size=rel_test_size,
        random_state=random_state,
        shuffle=True
    )

    def subset_by_episodes(full_df, eps_df):
        return full_df.merge(eps_df, on=["season", "episode"], how="inner").reset_index(drop=True)

    train_df = subset_by_episodes(df, train_eps)
    dev_df = subset_by_episodes(df, dev_eps)
    test_df = subset_by_episodes(df, test_eps)

    if verbose:
        def summarize(name, split_df, split_eps):
            print("#" * 60)
            print(f"{name}")
            print(f"Episodes: {len(split_eps)}")
            print(f"Utterances: {len(split_df)}")
            print("Episode list:")
            print(split_eps.sort_values(["season", "episode"]).to_string(index=False))
            if "annotation_tag" in split_df.columns:
                print("\nAnnotation distribution:")
                print(split_df["annotation_tag"].value_counts(normalize=True).round(4))

        print(f"Total episodes: {n_episodes}")
        summarize("TRAIN", train_df, train_eps)
        summarize("DEV", dev_df, dev_eps)
        summarize("TEST", test_df, test_eps)

    return train_df, dev_df, test_df


def save_splits(
    train_df: pd.DataFrame,
    dev_df: pd.DataFrame,
    test_df: pd.DataFrame,
    output_dir: str | Path = Path(__file__).resolve().parent.parent / "data" / "data_split_by_episode"
):
    output_path = Path(output_dir).resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    train_df.to_json(output_path / "train.json", orient="records", force_ascii=False, indent=2)
    dev_df.to_json(output_path / "dev.json", orient="records", force_ascii=False, indent=2)
    test_df.to_json(output_path / "test.json", orient="records", force_ascii=False, indent=2)

    train_df.to_csv(output_path / "train.csv", index=False)
    dev_df.to_csv(output_path / "dev.csv", index=False)
    test_df.to_csv(output_path / "test.csv", index=False)

    print(f"Saved splits to: {output_path.resolve()}")


if __name__ == "__main__":
    print("Script started")

    input_path = (
        Path(__file__).resolve().parent.parent.parent.parent/ "data" / "annotations" / "friends_annotated.json"
        )
    print(f"Loading file from: {input_path.resolve()}")

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)
    print(f"Loaded {len(df)} rows")

    train_df, dev_df, test_df = split_data_episode_level(
        df,
        dev_size=0.125,
        test_size=0.125,
        # change random state for different splits
        random_state=7,
        verbose=True
    )

    save_splits(train_df, dev_df, test_df)