"""
merge_annotations.py
Merge annotated Friends corpus files into a single JSON file.

Usage:
    python merge_annotations.py friends_s1_annotated.json friends_s2_annotated.json friends_s3_annotated.json friends_s4_annotated.json -o friends_corpus_merged.json
"""

import json
import argparse
from pathlib import Path


def load_corpus_file(filepath: str) -> list[dict]:
    """Load a single corpus file. Expects a JSON file containing a list of records."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {filepath}, got {type(data).__name__}")

    return data


def merge_corpora(input_files: list, output_file: str):
    """Merge multiple corpus files into one without modifying any fields."""
    all_records = []

    for filepath in input_files:
        print(f"Reading: {filepath}")
        try:
            records = load_corpus_file(filepath)
            all_records.extend(records)
            print(f"  Loaded {len(records)} records")
        except Exception as e:
            print(f"  Error: {e}")

    out_path = Path(output_file)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_records, f, ensure_ascii=False, indent=2)

    print(f"\nMerge complete: {len(all_records)} total records")
    print(f"Saved to: {out_path.resolve()}")


def main():
    parser = argparse.ArgumentParser(
        description="Merge annotated Friends corpus files into a single JSON file."
    )
    parser.add_argument(
        "input_files",
        nargs="+",
        help="Input JSON files e.g.: friends_s1_annotated.json friends_s2_annotated.json ...",
    )
    parser.add_argument(
        "-o", "--output",
        default="merge_annotations.json",
        help="Output filename (default: merge_annotations.json)",
    )
    args = parser.parse_args()

    print("=" * 50)
    print("Friends Corpus Merge Tool")
    print("=" * 50)
    merge_corpora(args.input_files, args.output)


if __name__ == "__main__":
    main()
