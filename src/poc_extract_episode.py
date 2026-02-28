#!/usr/bin/env python3
"""
POC for COLX 523 Sprint 1
- Load an existing Friends transcripts TSV
- Extract one episode (season_id + episode_id)
- Export structured JSONL for downstream annotation / web search

Expected TSV columns (minimum):
    season_id, episode_id, scene_id, utterance_id, speaker, transcript
Optional:
    tokens

Usage:
    python src/poc_extract_episode.py \
        --tsv data/friends_transcripts.tsv \
        --season s01 \
        --episode e01 \
        --out data/poc_s01_e01.jsonl
"""
#!/usr/bin/env python3

import argparse
import csv
import json
import os


def ensure_parent_dir(path):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


def normalize_speaker(s):
    s = (s or "").strip()
    if not s or s.lower() == "unknown":
        return "UNKNOWN"
    return s


def normalize_text(s):
    s = (s or "").strip()
    return " ".join(s.split())


def extract_data(tsv_path, season=None, episode=None):
    results = []

    with open(tsv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")

        for row in reader:
            if season and row["season_id"] != season:
                continue
            if episode and row["episode_id"] != episode:
                continue

            results.append({
                "season_id": row["season_id"],
                "episode_id": row["episode_id"],
                "scene_id": row["scene_id"],
                "utterance_id": row["utterance_id"],
                "speaker": normalize_speaker(row["speaker"]),
                "utterance": normalize_text(row["transcript"])
            })

    return results


def save_jsonl(data, out_path):
    ensure_parent_dir(out_path)

    with open(out_path, "w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tsv", required=True)
    parser.add_argument("--season", default=None)
    parser.add_argument("--episode", default=None)
    parser.add_argument("--out", required=True)

    args = parser.parse_args()

    data = extract_data(args.tsv, args.season, args.episode)
    save_jsonl(data, args.out)

    print("Extraction complete.")
    print(f"Total utterances: {len(data)}")
    print(f"Output file: {args.out}")


if __name__ == "__main__":
    main()