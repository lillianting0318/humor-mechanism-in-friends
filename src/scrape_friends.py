"""
Scrape all Friends transcripts from https://fangj.github.io/friends/

Pipeline:
    Step 1: Fetch + cache index page -> data/raw/index.html, parse episode list
    Step 2: For each episode: fetch + cache HTML -> data/raw/episodes/SxxE*.html
    Step 3: Parse transcript -> list of {speaker, line} then add prev/next speaker
    Step 4: Write per-episode JSONL -> data/episodes/SxxE*.jsonl (resume-able), then merge -> friends_corpus.json

Caches raw HTML and per-episode JSONL for resume, then merges into
a single JSON output with fields:
  season, episode, title, speaker, line, prev_speaker, next_speaker

Handles three HTML formats found across the site:
  1. <b>Speaker:</b> line text     (most S1-S8 episodes)
  2. ALLCAPS NAME: line text       (some S2 episodes)
  3. Speaker: line text  (plain)   (most S9-S10 episodes)
"""

import json
import re
import time
import requests
from pathlib import Path
from bs4 import BeautifulSoup

BASE_URL = "https://fangj.github.io/friends"
INDEX_URL = f"{BASE_URL}/"

# ── Step 0: Helpers (paths, IO, ids) ─────────────────────────────────────────
def eid(season: int, episode) -> str:
    # episode can be int (e.g., 1) or str like "12-13"
    if isinstance(episode, int):
        return f"S{season:02d}E{episode:02d}"
    return f"S{season:02d}E{episode}"

def ensure_parent(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)

def write_text(path: Path, text: str):
    ensure_parent(path)
    path.write_text(text, encoding="utf-8")


# ── Step 1: Parse the index page to get episode metadata ─────────────────────

def get_episode_list(raw_dir: Path, force: bool, retries: int = 2) -> list[dict]:
    """
    Parse the index page and return a list of dicts:
      {season: int, episode: int|str, title: str, url: str}
    Uses cached data/raw/index.html for resume.
    Inputs:
        - data/raw/index.html (cache) or downloads INDEX_URL
    Outputs:
        - list of episode metadata dicts
    """
    index_path = raw_dir / "index.html"

    if index_path.exists() and not force:
        html = index_path.read_text(encoding="utf-8")
    else:
        html = None
        for attempt in range(retries + 1):
            try:
                resp = requests.get(INDEX_URL, timeout=15)
                resp.raise_for_status()
                html = resp.text
                break
            except requests.RequestException:
                if attempt < retries:
                    time.sleep(2)
        if html is None:
            raise RuntimeError("Failed to fetch index page.")
        write_text(index_path, html)

    soup = BeautifulSoup(html, "html.parser")

    episodes = []
    current_season = 0

    for tag in soup.find_all(["h3", "a"]):
        if tag.name == "h3":
            m = re.search(r"SEASON\s+(\d+)", tag.get_text(), re.IGNORECASE)
            if m:
                current_season = int(m.group(1))
            continue

        href = tag.get("href", "")
        if not href.startswith("season/"):
            continue

        text = tag.get_text(strip=True)
        m = re.match(r"^(\d[\d\-]+)\s+(.+)$", text)
        if not m:
            continue

        ep_raw = m.group(1)    # e.g. "101", "212-213", "1017-1018"
        title = m.group(2).strip()
        url = f"{BASE_URL}/{href}"

        # Strip the season prefix to get clean episode number(s)
        # Season is 1-2 digits; episode is always 2 digits in the raw code
        # "101" -> season=1, ep=01 -> 1
        # "1017" -> season=10, ep=17
        # "212-213" -> season=2, ep="12-13"
        season_prefix = str(current_season)
        parts = ep_raw.split("-")
        clean_parts = []
        for part in parts:
            if part.startswith(season_prefix):
                clean_parts.append(int(part[len(season_prefix):]))
            else:
                clean_parts.append(int(part))

        if len(clean_parts) == 1:
            episode = clean_parts[0]
        else:
            episode = "-".join(str(x) for x in clean_parts)

        episodes.append({
            "season": current_season,
            "episode": episode,
            "title": title,
            "url": url,
        })

    return episodes


# ── Step 2: Episode fetch + transcript parsing ───────────────────────────────────

# Known main cast abbreviations (used in some S2 episodes)
CAST_ALIASES = {
    "MNCA": "Monica", "CHAN": "Chandler", "PHOE": "Phoebe",
    "JOEY": "Joey", "ROSS": "Ross", "RACH": "Rachel",
    "ALL":  "All",   "BOTH": "Both",   "EVERYONE": "Everyone",
}

# Skip these as "speaker" names — they're metadata, not dialogue
SKIP_SPEAKERS = {
    "SCENE", "COMMERCIAL", "OPENING", "CLOSING", "END",
    "WRITTEN", "TELEPLAY", "TRANSCRI", "DIRECTED", "PRODUCED",
    "NOTE", "CREDITS",
}

# ── Step 2A: Episode HTML fetch + cache (raw/episodes/*.html) ────────────────
def get_episode_html(url: str, raw_path: Path, force: bool, retries: int = 2) -> str:
    """
    Fetch episode HTML with raw cache support.
    """
    if raw_path.exists() and not force:
        return raw_path.read_text(encoding="utf-8")

    html = None
    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            html = resp.text
            break
        except requests.RequestException:
            if attempt < retries:
                time.sleep(2)

    if html is None:
        raise RuntimeError(f"Failed to fetch episode page: {url}")

    write_text(raw_path, html)
    return html

# ── Step 2B: Episode transcript parsing (HTML -> utterances) ─────────────────
def normalize_speaker(name: str) -> str:
    """Clean up and normalize a speaker name."""
    name = re.sub(r"\s+", " ", name).strip()
    upper = name.upper()
    if upper in CAST_ALIASES:
        return CAST_ALIASES[upper]
    return name.title() if name.isupper() else name


def should_skip_speaker(name: str) -> bool:
    """Return True if this 'speaker' is actually metadata."""
    upper = name.upper()
    return any(kw in upper for kw in SKIP_SPEAKERS)

def parse_bold(soup: BeautifulSoup) -> list[dict]:
    """
    Format 1: <b>Speaker:</b> line text      (most S1-S8, uses <p> wrappers)
    Format 1b: <b>Speaker</b>: line text     (S01E16, some S10)
    Format 1c: <strong>Speaker</strong>: text (S09-S10, may use <br> not <p>)

    Strategy: find all <b> and <strong> tags directly. For each, check if it
    looks like a speaker label, then extract text that follows until the next
    bold tag or block boundary.
    """
    utterances = []

    # First, try the original <p>-based approach (works for most episodes)
def parse_bold(soup: BeautifulSoup) -> list[dict]:
    utterances = []
    last_speaker = None

    for p in soup.find_all("p"):
        bold = p.find("b") or p.find("strong")
        if not bold:
            text = p.get_text(" ", strip=True).strip()
            if last_speaker and text:
                # optional: ignore obvious scene markers
                # (you already remove [...] later, so this is just extra safety)
                if re.match(r"^\[.*\]$", text):
                    continue

                utterances.append({"speaker": last_speaker, "line": text})
            continue

        # Case B: normal "Speaker:" line
        speaker_text = bold.get_text(strip=True)

        # <b>Speaker:</b>
        m = re.match(r"^(.+?):\s*$", speaker_text)
        if m:
            speaker = m.group(1).strip()
        else:
            # <b>Speaker</b>: text
            next_sib = bold.next_sibling
            if next_sib and isinstance(next_sib, str) and next_sib.lstrip().startswith(":"):
                speaker = speaker_text.strip()
            else:
                continue

        if should_skip_speaker(speaker):
            last_speaker = None
            continue

        speaker = normalize_speaker(speaker)
        last_speaker = speaker

        bold.decompose()
        line = p.get_text(" ", strip=True).strip()
        line = re.sub(r"^:\s*", "", line)

        if line:
            utterances.append({"speaker": speaker, "line": line})

    # If <p>-based approach found enough, use it
    if len(utterances) > 10:
        return utterances

    # Fallback: find <b>/<strong> tags directly (handles <br>-separated pages)
    utterances = []
    bold_tags = soup.find_all(["b", "strong"])
    for bold in bold_tags:
        speaker_text = bold.get_text(strip=True)

        # Try colon inside bold
        m = re.match(r"^(.+?):\s*$", speaker_text)
        if m:
            speaker = m.group(1).strip()
            colon_outside = False
        else:
            # Try colon outside bold
            next_sib = bold.next_sibling
            if next_sib and isinstance(next_sib, str) and next_sib.lstrip().startswith(":"):
                speaker = speaker_text.strip()
                colon_outside = True
            else:
                continue

        if should_skip_speaker(speaker):
            continue
        speaker = normalize_speaker(speaker)

        # Collect all text siblings after this bold tag until next bold/br/block
        parts = []
        node = bold.next_sibling
        while node:
            if hasattr(node, "name") and node.name in ("b", "strong", "br", "p", "div", "h1", "h2", "h3"):
                break
            if isinstance(node, str):
                parts.append(node)
            elif hasattr(node, "get_text"):
                parts.append(node.get_text())
            node = node.next_sibling

        line = "".join(parts).strip()
        if colon_outside:
            line = re.sub(r"^:\s*", "", line)
        if line:
            utterances.append({"speaker": speaker, "line": line})

    return utterances


def parse_allcaps(text: str) -> list[dict]:
    """
    Format 2: ALLCAPS NAME: line text   (some S2 episodes)
    Works on plain text extracted from HTML.
    """
    pattern = re.compile(r"^([A-Z][A-Z .'\-]+?):\s*(.+)", re.MULTILINE)
    utterances = []
    for m in pattern.finditer(text):
        speaker = m.group(1).strip()
        line = m.group(2).strip()
        if should_skip_speaker(speaker):
            continue
        speaker = normalize_speaker(speaker)
        if line:
            utterances.append({"speaker": speaker, "line": line})
    return utterances


def parse_plain(text: str) -> list[dict]:
    """
    Format 3: Speaker: line text   (S9-S10, some S1 episodes, mixed case, no tags)
    Handles both start-of-line AND mid-line speaker labels.
    Pre-processes text to insert newlines before speaker names that appear
    after sentence-ending punctuation, brackets, or multiple spaces.
    """
    # Normalize smart quotes and unicode dashes
    for old, new in [
        ("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
        ("\u2013", "-"), ("\u2014", "-"), ("\u0091", "'"), ("\u0092", "'"),
        ("\u0097", "-"),
    ]:
        text = text.replace(old, new)

    # Insert newlines before speaker labels that appear mid-line.
    # Catches: ...sentence.) Ross: ...  or  ...sentence. Ross: ...
    # The lookahead ensures we only split before "Name:" patterns.
    text = re.sub(
        r"""([.!?\])"'])\s+"""                           # sentence-ending punct + space
        r"""("""
        r"""[A-Z][A-Za-z']+"""                           # capitalized name
        r"""(?:[\s\-]+(?:and\s+)?[A-Za-z'.]+)*?"""       # optional multi-word name
        r"""\s*(?:\([^)]*\)\s*)?"""                       # optional (stage dir)
        r""":)""",                                        # colon
        r"\1\n\2",
        text,
    )

    # Also split on 2+ spaces before a speaker name
    text = re.sub(
        r"""  +("""
        r"""[A-Z][A-Za-z']+"""
        r"""(?:[\s\-]+(?:and\s+)?[A-Za-z']+)*?"""
        r"""\s*(?:\([^)]*\)\s*)?"""
        r""":)""",
        r"\n\1",
        text,
    )

    
    # Now parse with start-of-line anchor
    pattern = re.compile(
    r"^([A-Z][A-Za-z']+(?:[\s\-]+(?:and\s+)?[A-Za-z']+)*?)"
    r"(?:\s*\([^)]*\))?"
    r":\s*(.+)",
    re.MULTILINE,
    )
    utterances = []
    for m in pattern.finditer(text):
        speaker = m.group(1).strip()
        line = m.group(2).strip()
        if should_skip_speaker(speaker):
            continue
        if len(speaker) > 40:
            continue
        speaker = normalize_speaker(speaker)
        if line:
            utterances.append({"speaker": speaker, "line": line})
    return utterances


def parse_transcript(html: str) -> list[dict]:
    """
    Auto-detect format and parse. Tries all three parsers and
    picks the one that extracts the most utterances.
    """
    soup = BeautifulSoup(html, "html.parser")
    plain_text = soup.get_text("\n")

    # Normalize smart quotes/dashes globally for text-based parsers
    for old, new in [
        ("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
        ("\u2013", "-"), ("\u2014", "-"), ("\u0091", "'"), ("\u0092", "'"),
        ("\u0097", "-"),
    ]:
        plain_text = plain_text.replace(old, new)

    results = {
        "bold":    parse_bold(soup),
        "allcaps": parse_allcaps(plain_text),
        "plain":   parse_plain(plain_text),
    }

    # Pick the parser that found the most lines
    best = max(results, key=lambda k: len(results[k]))
    return results[best]

def clean_line(text: str) -> str:
    """
    Clean an utterance line:
      - remove newlines / collapse whitespace
      - strip
    """
    if not text:
        return ""

    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")

    return text


# ── Step 3: Add prev/next speaker context ────────────────────────────────────

def add_context(utterances: list[dict]) -> list[dict]:
    """Add prev_speaker and next_speaker fields to each utterance."""
    enriched = []
    for i, u in enumerate(utterances):
        enriched.append({
            **u,
            "prev_speaker": utterances[i - 1]["speaker"] if i > 0 else None,
            "next_speaker": utterances[i + 1]["speaker"] if i < len(utterances) - 1 else None,
        })
    return enriched

# ── Step 4A: Write per-episode outputs (episodes/*.jsonl) ────────────────────

def write_jsonl(path: Path, rows: list[dict]):
    ensure_parent(path)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

# ── Step 4B: Merge all episode JSONL -> one JSON array ───────────────────────

def merge_episodes_jsonl_to_json(episodes_dir: Path, out_json: Path) -> list[dict]:
    files = sorted(episodes_dir.glob("S??E*.jsonl"))
    all_rows: list[dict] = []

    for fp in files:
        with fp.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    all_rows.append(json.loads(line))

    # deterministic ordering
    def episode_sort_key(ep):
        # ep can be int or "12-13"
        if isinstance(ep, int):
            return (ep, ep)
        if isinstance(ep, str) and "-" in ep:
            a, b = ep.split("-", 1)
            return (int(a), int(b))
        # fallback (e.g., "12")
        return (int(ep), int(ep))

    all_rows.sort(
        key=lambda x: (x["season"],) + episode_sort_key(x["episode"])
        )
    
    ensure_parent(out_json)
    out_json.write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[MERGE] {len(files)} episode files -> {out_json} (rows={len(all_rows)})")
    return all_rows

# ── Step 4C: Scrape everything ───────────────────────────────────────────────

def scrape_all(
    raw_dir: Path,
    episodes_dir: Path,
    delay: float = 0.5,
    force: bool = False,
    retries: int = 2,
) -> None:
    """
    pipeline:
      1) cache data/raw/index.html
      2) cache data/raw/episodes/SxxExx.html per episode
      3) write processed episodes/SxxExx.jsonl per episode (resume-able)
      4) merge later to a single JSON array
    """
    (raw_dir / "episodes").mkdir(parents=True, exist_ok=True)
    episodes_dir.mkdir(parents=True, exist_ok=True)

    episode_list = get_episode_list(raw_dir=raw_dir, force=force, retries=retries)
    print(f"Found {len(episode_list)} episode pages to scrape.\n")

    failed = []

    for info in episode_list:
        season = info["season"]
        episode = info["episode"]
        title = info["title"]
        url = info["url"]

        ep_id = eid(season, episode)

        out_jsonl = episodes_dir / f"{ep_id}.jsonl"
        raw_html = raw_dir / "episodes" / f"{ep_id}.html"

        # resume: processed exists -> skip
        if out_jsonl.exists() and not force:
            print(f"  {ep_id} {title[:50]:<50s}  [SKIP]")
            continue

        print(f"  {ep_id} {title[:50]:<50s}", end="", flush=True)

        try:
            html = get_episode_html(url=url, raw_path=raw_html, force=force, retries=retries)
        except Exception as e:
            print(f"  ✗ {e}")
            failed.append((season, episode, title))
            continue

        utterances = parse_transcript(html)
        utterances = add_context(utterances)

        # clean + filter FIRST
        utterances = parse_transcript(html)

        # 1) clean + filter first
        cleaned_utterances = []
        for u in utterances:
            line = clean_line(u["line"])
            if line:
                cleaned_utterances.append({"speaker": u["speaker"], "line": line})

        # 2) add context based on cleaned sequence
        cleaned_utterances = add_context(cleaned_utterances)

        # 3) build rows from cleaned_utterances (NOT from utterances)
        rows = []
        for u in cleaned_utterances:
            rows.append({
                "season": season,
                "episode": episode,
                "title": title,
                "speaker": u["speaker"],
                "line": u["line"],
                "prev_speaker": u.get("prev_speaker"),
                "next_speaker": u.get("next_speaker"),
            })

        write_jsonl(out_jsonl, rows)
        print(f"  {len(rows):>4d} lines -> {out_jsonl.name}")

        time.sleep(delay)

    if failed:
        print(f"\n Failed episodes ({len(failed)}):")
        for s, e, t in failed:
            print(f"    {eid(s, e)} {t}")

# ── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scrape all Friends transcripts (Sprint2)")
    parser.add_argument("--delay", type=float, default=0.5,
                    help="Delay between requests in seconds (default: 0.5)")
    parser.add_argument("--retries", type=int, default=2,
                        help="Number of retries per episode on failure (default: 2)")
    parser.add_argument("--data-dir", default="data",
                        help="Base data directory (default: data/)")
    parser.add_argument("--raw-dir", default=None,
                        help="Raw cache dir (default: <data-dir>/raw)")
    parser.add_argument("--episodes-dir", default=None,
                        help="Per-episode processed dir (default: <data-dir>/episodes)")
    parser.add_argument("--force", action="store_true",
                        help="Re-fetch and re-process even if cached files exist")
    parser.add_argument("-o", "--output", default="friends_corpus.json",
                        help="Final merged JSON file (default: friends_corpus.json)") 

    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    raw_dir = Path(args.raw_dir) if args.raw_dir else (data_dir / "raw")
    episodes_dir = Path(args.episodes_dir) if args.episodes_dir else (data_dir / "episodes")
    out_json = Path(args.output)

    scrape_all(
        raw_dir=raw_dir,
        episodes_dir=episodes_dir,
        delay=args.delay,
        force=args.force,
        retries=args.retries,
    )

    merged = merge_episodes_jsonl_to_json(episodes_dir, out_json)

# ── Summary stats ──
    n_eps = len({(u["season"], u["episode"]) for u in merged})
    n_lines = len(merged)
    speakers = {u["speaker"] for u in merged}
    word_count = sum(len(u["line"].split()) for u in merged)

    print(f"\n{'='*60}")
    print(f"  Episodes scraped:   {n_eps}")
    print(f"  Total utterances:   {n_lines:,}")
    print(f"  Unique speakers:    {len(speakers)}")
    print(f"  Total words (est):  {word_count:,}")
    print(f"  Raw cache dir:      {raw_dir}")
    print(f"  Episodes dir:       {episodes_dir}")
    print(f"  Output:             {out_json}")
    print(f"{'='*60}")
    