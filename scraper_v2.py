"""
Scrape all Friends transcripts from https://fangj.github.io/friends/
Outputs a single JSON file with fields:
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
from bs4 import BeautifulSoup

BASE_URL = "https://fangj.github.io/friends"
INDEX_URL = f"{BASE_URL}/"


# ── Step 1: Parse the index page to get episode metadata ─────────────────────

def get_episode_list() -> list[dict]:
    """
    Parse the index page and return a list of dicts:
      {season: int, episode: int|str, title: str, url: str}
    """
    resp = requests.get(INDEX_URL)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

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


# ── Step 2: Parse a single transcript page ───────────────────────────────────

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


def normalize_speaker(name: str) -> str:
    """Clean up and normalize a speaker name."""
    name = name.strip()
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
    for p in soup.find_all("p"):
        bold = p.find("b") or p.find("strong")
        if not bold:
            continue
        speaker_text = bold.get_text(strip=True)

        # Try format 1a: colon inside bold — <b>Speaker:</b>
        m = re.match(r"^(.+?):\s*$", speaker_text)
        if m:
            speaker = m.group(1).strip()
        else:
            # Try format 1b: colon outside bold — <b>Speaker</b>: text
            next_sib = bold.next_sibling
            if next_sib and isinstance(next_sib, str) and next_sib.lstrip().startswith(":"):
                speaker = speaker_text.strip()
            else:
                continue

        if should_skip_speaker(speaker):
            continue
        speaker = normalize_speaker(speaker)
        bold.decompose()
        line = p.get_text(strip=True).strip()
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
        r"""(?:[\s\-]+(?:and\s+)?[A-Za-z'.]+)*?"""
        r"""\s*(?:\([^)]*\)\s*)?"""
        r""":)""",
        r"\n\1",
        text,
    )

    # Now parse with start-of-line anchor
    pattern = re.compile(
        r"^([A-Z][A-Za-z']+(?:[\s\-]+(?:and\s+)?[A-Za-z'.]+)*?)"  # name(s)
        r"(?:\s*\([^)]*\))?"                                        # optional (stage dir)
        r":\s*(.+)",                                                 # colon + line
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


# ── Step 4: Scrape everything ────────────────────────────────────────────────

def scrape_all(
    delay: float = 0.5,
    save_html: bool = False,
    html_dir: str = "html",
    retries: int = 2,
) -> list[dict]:
    """
    Scrape all episodes and return a flat list of utterance dicts.

    Args:
        delay:     seconds to wait between requests (be polite)
        save_html: if True, also save raw HTML files to html_dir/
        html_dir:  directory name for raw HTML files
        retries:   number of retries on connection failure
    """
    import os

    if save_html:
        os.makedirs(html_dir, exist_ok=True)

    episode_list = get_episode_list()
    print(f"Found {len(episode_list)} episode pages to scrape.\n")

    all_utterances = []
    failed = []

    for info in episode_list:
        season = info["season"]
        episode = info["episode"]
        title = info["title"]
        url = info["url"]

        ep_label = str(episode)
        print(f"  S{season:02d}E{ep_label:<8s} {title[:50]:<50s}", end="", flush=True)

        # Fetch with retries
        html = None
        for attempt in range(retries + 1):
            try:
                resp = requests.get(url, timeout=15)
                resp.raise_for_status()
                html = resp.text
                break
            except requests.RequestException as e:
                if attempt < retries:
                    time.sleep(2)
                else:
                    print(f"  ✗ {e}")
                    failed.append((season, episode, title))

        if html is None:
            continue

        if save_html:
            fname = url.split("/")[-1]
            with open(os.path.join(html_dir, fname), "w", encoding="utf-8") as f:
                f.write(html)

        utterances = parse_transcript(html)
        utterances = add_context(utterances)

        # Attach episode metadata
        for utterance in utterances:
            utterance["season"] = season
            utterance["episode"] = episode
            utterance["title"] = title

        all_utterances.extend(utterances)
        print(f"  {len(utterances):>4d} lines")

        time.sleep(delay)

    if failed:
        print(f"\n⚠ Failed episodes ({len(failed)}):")
        for s, e, t in failed:
            print(f"    S{s:02d}E{e} {t}")

    return all_utterances


# ── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scrape all Friends transcripts")
    parser.add_argument("--delay", type=float, default=0.5,
                        help="Delay between requests in seconds (default: 0.5)")
    parser.add_argument("--retries", type=int, default=2,
                        help="Number of retries per episode on failure (default: 2)")
    parser.add_argument("--save-html", action="store_true",
                        help="Also save raw HTML files to --html-dir")
    parser.add_argument("--html-dir", default="html",
                        help="Directory for raw HTML (default: html/)")
    parser.add_argument("-o", "--output", default="friends_corpus.json",
                        help="Output JSON file (default: friends_corpus.json)")
    args = parser.parse_args()

    data = scrape_all(
        delay=args.delay,
        save_html=args.save_html,
        html_dir=args.html_dir,
        retries=args.retries,
    )

    # Reorder keys for clean output
    ordered = []
    for utterance in data:
        ordered.append({
            "season":       utterance["season"],
            "episode":      utterance["episode"],
            "title":        utterance["title"],
            "speaker":      utterance["speaker"],
            "line":         utterance["line"],
            "prev_speaker": utterance["prev_speaker"],
            "next_speaker": utterance["next_speaker"],
        })

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(ordered, f, ensure_ascii=False, indent=2)

    # ── Summary stats ──
    n_eps = len({(u["season"], u["episode"]) for u in ordered})
    n_lines = len(ordered)
    speakers = {u["speaker"] for u in ordered}
    word_count = sum(len(u["line"].split()) for u in ordered)

    print(f"\n{'='*60}")
    print(f"  Episodes scraped:   {n_eps}")
    print(f"  Total utterances:   {n_lines:,}")
    print(f"  Unique speakers:    {len(speakers)}")
    print(f"  Total words (est):  {word_count:,}")
    print(f"  Output:             {args.output}")
    print(f"{'='*60}")
