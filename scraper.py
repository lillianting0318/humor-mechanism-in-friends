"""Scrape a Friends transcript into 1. HTML and 2. JSON with speaker and line fields."""

import json
import re
import requests
from bs4 import BeautifulSoup

BASE = "https://fangj.github.io/friends/season"


def scrape_episode(episode_id: str = "0101") -> list[dict]:
    """Scrape a single episode, returning a list of {speaker, line} dicts."""
    url = f"{BASE}/{episode_id}.html"
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    utterances = []
    for p in soup.find_all("p"):
        # Speaker names are in <b> tags, e.g. <b>Monica:</b>
        bold = p.find("b")
        if not bold:
            continue
        speaker_text = bold.get_text(strip=True)
        # Match "Name:" pattern
        match = re.match(r"^(.+?):\s*$", speaker_text)
        if not match:
            continue
        speaker = match.group(1).strip()
        # Remove the bold tag and get the rest as the line
        bold.decompose()
        line = p.get_text(strip=True).strip()
        if line:
            utterances.append({"speaker": speaker, "line": line})

    return utterances

def fetch_html(episode_id: str = "0101") -> str:
    """Fetch raw HTML for an episode."""
    url = f"{BASE}/{episode_id}.html"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.text

def save_json(utterances: list[dict], path: str):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(utterances, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    episode = "0101"  # Change here
    utterances = scrape_episode(episode)

    # Save both formats
    html = fetch_html(episode)
    html_path = f"friends_{episode}.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Saved raw HTML to {html_path}")


    save_json(utterances, f"friends_{episode}.json")

    print(f"Extracted {len(utterances)} utterances")
    print(f"Saved to friends_{episode}.json")
    print(f"\nFirst 5 lines:")
    for u in utterances[:5]:
        print(json.dumps(u, ensure_ascii=False))