"""
data_loader.py
--------------
Loads the Friends corpus and annotated data from JSON files on server startup.
Builds an in-memory inverted index for fast full-text search so that every
search query is served from memory rather than re-reading the files.

Public names intended for import by other modules
--------------------------------------------------
    CORPUS: normalised list of all utterance dicts
    ANNOTATED: normalised list of annotated utterances
    INVERTED_INDEX: token -> [corpus indices]  (used by search router)
    CORPUS_STATS: pre-computed summary dict (used by future stats router)
    get_annotation   O(1) lookup: (season, episode, line) -> annotation or None
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

######################## File paths ######################### 
_BACKEND_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _BACKEND_DIR.parent.parent
_DATA_DIR = _PROJECT_ROOT / "data"

CORPUS_PATH = _DATA_DIR / "corpus" / "friends_corpus.json"
ANNOTATED_PATH = _DATA_DIR / "annotations" / "friends_annotated.json"


######################## Schema & validation ###################

def load_json(path: str | Path) -> list[dict[str, Any]]:
    """
    Load a JSON file that must contain a list of dictionaries.

    Parameters
    ----------
    path : str | Path
    Path to the JSON file.

    Returns
    -------
    list[dict[str, Any]]
    Raw records exactly as stored.

    Raises
    ------
    FileNotFoundError:
    If the file does not exist.
    ValueError:
    If the top level JSON value is not a list, or any element is not a dict.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"{path.name}: expected a JSON list, got {type(data).__name__}.")
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"{path.name}: record at index {i} is not a dict.")
    return data


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    """
    Coerce one raw utterance record into a consistent schema.

    Missing keys are filled with safe defaults so the downstream code never has
    to call .get() with fallbacks.

    Parameters
    ----------
    record : dict[str, Any]
        One raw record from the corpus or annotation JSON.

    Returns
    -------
    dict[str, Any]
        Record with all expected keys guaranteed to be present.
    """
    return {
        "season": record.get("season"),
        "episode": record.get("episode"),
        "title": record.get("title", ""),
        "speaker": record.get("speaker", ""),
        "line": record.get("line", ""),
        "prev_speaker": record.get("prev_speaker"),
        "next_speaker": record.get("next_speaker"),
        "annotation_tag": record.get("annotation_tag"),
        "annotation_note": record.get("annotation_note"),
    }


def load_corpus(path: str | Path) -> list[dict[str, Any]]:
    """
    Load and normalise a Friends corpus or annotated JSON file.

    Parameters
    ----------
    path : str | Path
    Path to the JSON file.

    Returns
    -------
    list[dict[str, Any]]
    Normalised records ready for indexing and search.
    """
    raw_data = load_json(path)
    result = []
    for r in raw_data:
        result.append(normalize_record(r))
    return result


########################### Search index ################################

def _tokenize(text: str) -> list[str]:
    """
    Lowercase and split text into word tokens.

    Apostrophes are preserved, contractions like "don't" are kept intact.

    Parameters
    ----------
    text : str
    Raw utterance line.

    Returns
    -------
    list[str]
    Sequence of lowercase tokens.
    """
    return re.findall(r"[a-z0-9']+", text.lower())


def _build_inverted_index(utterances: list[dict[str, Any]]) -> dict[str, list[int]]:
    """
    Build an inverted index from a list of normalised utterance dicts.

    Each word token maps to a sorted list of integer positions in
    `utterances`.  Duplicate occurrences within the same utterance are
    collapsed, which one posting per document per token.

    Parameters
    ----------
    utterances : list[dict[str, Any]]
    Normalised corpus records, each with a 'line' field.

    Returns
    -------
    dict[str, list[int]]
    Mapping token -> sorted list of corpus indices.
    """
    index: dict[str, list[int]] = defaultdict(list)
    for i, utt in enumerate(utterances):
        seen: set[str] = set()
        for token in _tokenize(utt["line"]):
            if token not in seen:
                index[token].append(i)
                seen.add(token)
    return dict(index)


def _build_annotated_lookup(annotated: list[dict[str, Any]],) -> dict[tuple[int, int, str], dict[str, Any]]:
    """
    Build an O(1) lookup table from annotated records.

    Key  : (season, episode, line)
    Value: the full normalised annotation record

    Parameters
    ----------
    annotated : list[dict[str, Any]]
    Normalised annotation records.

    Returns
    -------
    dict mapping (season, episode, line) → record
    """
    return {(r["season"], r["episode"], r["line"]): r for r in annotated}


############################## Statistics (pre-computed for future using) ########################################

def _compute_corpus_stats(corpus: list[dict[str, Any]], annotated: list[dict[str, Any]],) -> dict[str, Any]:
    """
    Pre-compute summary statistics so the future statistics router
    (stats.py) can serve them without re-iterating the corpus.

    Requires:
    
    from data_loader import CORPUS_STATS

    Parameters
    ----------
    corpus    : normalised full corpus records
    annotated : normalised annotation records

    Returns
    -------
    dict with keys:
    total_utterances, total_tokens, seasons, total_episodes,
    top_speakers, all_speakers,
    annotation  (sub-dict: annotated_utterances, humor_utterances, tag_distribution, annotated_episodes)
    """
    total_tokens = sum(len(u["line"].split()) for u in corpus)
    seasons = sorted({u["season"] for u in corpus})
    episodes = {(u["season"], u["episode"]) for u in corpus}
    speaker_counts = Counter(u["speaker"] for u in corpus)

    tag_dist = Counter(r["annotation_tag"] for r in annotated)
    humor_count = sum(v for k, v in tag_dist.items() if k != "none")
    ann_episodes = {(r["season"], r["episode"]) for r in annotated}

    return {
        "total_utterances": len(corpus),
        "total_tokens": total_tokens,
        "seasons": seasons,
        "total_episodes": len(episodes),
        "top_speakers": speaker_counts.most_common(10),
        "all_speakers": sorted(speaker_counts),
        "annotation": {
            "annotated_utterances": len(annotated),
            "humor_utterances": humor_count,
            "tag_distribution": dict(tag_dist.most_common()),
            "annotated_episodes": len(ann_episodes),
        },
    }


########################## Module-level state — initialised ONCE at import time #####################

# All heavy work (JSON loading, index building) happens
# here so that individual search queries never re-read files or re-scan
# the corpus from scratch.

print("Loading corpus data…")

CORPUS: list[dict[str, Any]] = load_corpus(CORPUS_PATH)
ANNOTATED: list[dict[str, Any]] = load_corpus(ANNOTATED_PATH)
INVERTED_INDEX: dict[str, list[int]] = _build_inverted_index(CORPUS)
_ANNOTATED_KEY: dict[tuple[int, int, str], dict[str, Any]] = _build_annotated_lookup(ANNOTATED)
CORPUS_STATS: dict[str, Any] = _compute_corpus_stats(CORPUS, ANNOTATED)

print(
    f"Corpus: {len(CORPUS):,} utterances | "
    f"{CORPUS_STATS['total_tokens']:,} tokens | "
    f"{CORPUS_STATS['total_episodes']} episodes"
)
print(
    f"Annotated: {len(ANNOTATED):,} utterances across "
    f"{CORPUS_STATS['annotation']['annotated_episodes']} episodes"
)
print(f"Index: {len(INVERTED_INDEX):,} unique tokens")


############################### Public accessor###################################

def get_annotation(season: int, episode: int, line: str) -> dict[str, Any] | None:
    """
    Return the annotation record for an utterance, or None if unannotated.

    Parameters
    ----------
    season: Season number.
    episode: Episode number within that season.
    line: Exact utterance text (matched character-for-character).

    Returns
    -------
    dict with annotation_tag, annotation_note, … or None.
    """
    return _ANNOTATED_KEY.get((season, episode, line))
