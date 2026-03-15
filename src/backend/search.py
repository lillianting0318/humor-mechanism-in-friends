"""
search.py
---------
Full-text keyword search and annotation browsing for the Friends corpus.

Endpoints
---------
GET /api/search
    Keyword search over all utterances using the pre-built inverted
    index from data_loader.py.  Supports and multi-word queries, 
    speaker/season filters, and an "annotated only" toggle that 
    restricts results to the annotated utterances.

GET /api/context/{index}
    Returns the conversational context (surrounding lines, same episode)
    for a given corpus utterance index.

GET /api/annotations
    Browse the annotated subset directly, with optional tag / speaker /
    season filters.  No keyword query required.

GET /api/speakers
    Returns all unique speaker names (used to populate frontend dropdowns).
"""

import re
from typing import Optional

from fastapi import APIRouter, Query, HTTPException
from data_loader import CORPUS, ANNOTATED, INVERTED_INDEX, CORPUS_STATS, get_annotation

router = APIRouter(tags=["search"])

MAX_RESULTS = 50

_ANNOTATED_SEASONS = sorted({r["season"] for r in ANNOTATED})
_MAX_ANNOTATED_SEASON = max(_ANNOTATED_SEASONS)


########################## Internal helpers #################################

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



def _intersect_posting_lists(lists: list[list[int]]) -> list[int]:
    """
    Return the sorted intersection of multiple sorted integer lists.
    Used to implement AND semantics for multi-word keyword search.

    Args:
    lists: One posting list per query token, each already sorted.

    Returns:
    Sorted list of corpus indices that appear in every posting list.
    """
    if not lists:
        return []
    result = set(lists[0])
    for lst in lists[1:]:
        result &= set(lst)
    return sorted(result)


def _enrich_utterance(idx: int) -> dict:
    """
    Return a copy of the utterance at position `idx` in CORPUS, augmented
    with its corpus index and any available annotation fields.

    Args:
    idx: Integer position into the CORPUS list.

    Returns:
    Utterance dict with added keys:
            index - the corpus position (int)
            annotation_tag - humor tag string or None
            annotation_note - free-text note or None
    """
    utt = CORPUS[idx].copy()
    utt["index"] = idx

    ann = get_annotation(utt["season"], utt["episode"], utt["line"])
    utt["annotation_tag"]  = ann.get("annotation_tag")  if ann else None
    utt["annotation_note"] = ann.get("annotation_note") if ann else None

    return utt


########################### Endpoints #######################################

@router.get("/search")
def search_corpus(
    q: str = Query(
        ...,
        description= "One or more keywords separated by spaces. "
                    "All keywords must appear in the line (AND logic)."
    ),
    speaker: Optional[str] = Query(
        None, description= "Case-insensitive speaker name filter."
    ),
    season: Optional[int] = Query(
        None, ge=1, le=10, description= "Filter by season number (1-10)."
    ),
    episode: Optional[int] = Query(
        None, ge=1, description= "Filter by episode number"
    ),
    
    annotated_only: bool = Query(
        False,
        description="When true, only return utterances that have been annotated."
    ),
    annotation_status: Optional[str] = Query(
        None,
        description="Filter by annotation status: annotated or unannotated."
    ),  
    limit: int = Query(
        20, ge=1, le=MAX_RESULTS,
        description= f"Maximum number of results to return (cap: {MAX_RESULTS})."
    ),
):
    """
    Search the full corpus by keyword(s).

    Uses the pre-built inverted index, so each query touches only the
    relevant posting lists rather than scanning all utterances.
    Multi-word queries use and logic: every token must be present in the
    line.  
    Results are enriched with annotation data where available.
    """
    tokens = _tokenize(q)
    if not tokens:
        raise HTTPException(
            status_code=400,
            detail="Query must contain at least one alphabetic word."
        )
    
    if annotation_status not in {None, "annotated", "unannotated"}:
        raise HTTPException(
            status_code=400,
            detail="annotation_status must be 'annotated' or 'unannotated'."
        )
    
    # Retrieve posting lists; unknown tokens produce an empty list (-> 0 hits)
    # Efficiency: query the pre-built inverted index instead of scanning
    # all utterances on every request. INVERTED_INDEX is loaded once at server
    # startup in data_loader.py.
    posting_lists = [INVERTED_INDEX.get(tok, []) for tok in tokens]
    candidate_idxs = _intersect_posting_lists(posting_lists)

    results = []
    for idx in candidate_idxs:
        utt = CORPUS[idx]
        ann = get_annotation(utt["season"], utt["episode"], utt["line"])

        if speaker and utt["speaker"].lower() != speaker.lower():
            continue
        if season is not None and utt["season"] != season:
            continue
        if episode is not None and utt["episode"] != episode:
            continue
        if annotated_only and ann is None:
            continue
        if annotation_status == "annotated" and ann is None:
            continue
        if annotation_status == "unannotated" and ann is not None:
            continue

        results.append(_enrich_utterance(idx))
        if len(results) >= limit:
            break

    return {
        "query": q,
        "total_found": len(candidate_idxs),
        "returned": len(results),
        "results": results,
    }


@router.get("/context/{index}")
def get_context(
    index: int,
    window: int = Query(
        1, ge=1, le=10,
        description="Number of utterances to show before and after the target." \
        "default = 2"
    ),
):
    """
    Return the conversational context surrounding a corpus utterance.

    Only lines from the same season/episode are included.

    Args:
    index: Corpus-level integer index of the target utterance.
    window: How many lines to include on each side of the target.
    """
    if index < 0 or index >= len(CORPUS):
        raise HTTPException(status_code=404, detail="Utterance index out of range.")

    target = CORPUS[index]
    start = max(0, index - window)
    end = min(len(CORPUS), index + window + 1)

    context = []
    for i in range(start, end):
        utt = CORPUS[i]
        if utt["season"] == target["season"] and utt["episode"] == target["episode"]:
            enriched = _enrich_utterance(i)
            enriched["is_target"] = (i == index)
            context.append(enriched)

    return {"target_index": index, "context": context}


@router.get("/annotations")
def browse_annotations(
    tag: Optional[str] = Query(None, description="Filter by humor tag."),
    speaker: Optional[str] = Query(None, description="Case-insensitive speaker name filter."),
    season: Optional[int] = Query(None, ge=1, le=_MAX_ANNOTATED_SEASON, description="Filter by annotated season."),
    episode: Optional[int] = Query(None, ge=1, description="Filter by annotated episode"),
    exclude_none: bool = Query(True, description="Exclude non-humorous ('none') utterances."),
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0, description="Pagination offset."),
):
    """
    Browse the annotated utterances without requiring a keyword query.
    Iterates CORPUS to preserve corpus index for context hover.
    Results are paginated via limit/offset.
    """
    filtered = []
    for i, utt in enumerate(CORPUS):
        ann = get_annotation(utt["season"], utt["episode"], utt["line"])
        if ann is None:
            continue

        ann_tag = ann.get("annotation_tag")

        if exclude_none and ann_tag == "none":
            continue
        if tag and ann_tag != tag:
            continue
        if speaker and utt["speaker"].lower() != speaker.lower():
            continue
        if season is not None and utt["season"] != season:
            continue
        if episode is not None and utt["episode"] != episode:
            continue

        filtered.append({
            "index": i,
            "season": utt["season"],
            "episode": utt["episode"],
            "title": utt["title"],
            "speaker": utt["speaker"],
            "line": utt["line"],
            "prev_speaker": utt.get("prev_speaker"),
            "next_speaker": utt.get("next_speaker"),
            "annotation_tag": ann_tag,
            "annotation_note": ann.get("annotation_note"),
        })

    total = len(filtered)
    paginated = filtered[offset: offset + limit]

    return {
        "total": total,
        "offset": offset,
        "returned": len(paginated),
        "results": paginated,
    }


@router.get("/speakers")
def list_speakers():
    """
    Return a deduplicated, sorted list of all speaker names in the corpus.
    Used by the frontend to populate speaker filter dropdowns.

    The list is served from CORPUS_STATS["all_speakers"], 
    so this endpoint does no iteration at all.
    """
    return {"speakers": CORPUS_STATS["all_speakers"]}

@router.get("/unannotated")
def browse_unannotated(
    speaker: Optional[str] = Query(None),
    season: Optional[int] = Query(None, ge=1, le=10),
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """
    Browse utterances that have NOT been annotated.
    Iterates CORPUS and excludes any record found in the annotated lookup.
    """
    filtered = []
    for i, utt in enumerate(CORPUS):
        ann = get_annotation(utt["season"], utt["episode"], utt["line"])
        if ann is not None:
            continue
        if speaker and utt["speaker"].lower() != speaker.lower():
            continue
        if season is not None and utt["season"] != season:
            continue
        entry = utt.copy()
        entry["index"] = i
        filtered.append(entry)

    total = len(filtered)
    paginated = filtered[offset: offset + limit]
    return {"total": total, "offset": offset, "returned": len(paginated), "results": paginated}
