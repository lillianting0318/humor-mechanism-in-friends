## 1. Overview

This corpus contains transcripts from the American TV sitcom *Friends*. The data was automatically scraped from the website:  
https://fangj.github.io/friends/

The goal of this corpus is to create a structured, speaker-attributed dialogue dataset suitable for computational analysis of conversational phenomena such as humor mechanisms.

To construct the corpus, we developed a reproducible and resume-able scraping pipeline that:

1. Crawl and cache the episode index page  
2. Download and cache individual episode transcript pages  
3. Parse multiple transcript formats into structured utterances  
4. Normalize speaker names and clean dialogue text  
5. Add conversational context (`prev_speaker`, `next_speaker`)  
6. Save per-episode JSONL files for safe resumption  
7. Merge all episodes into a final JSON corpus (`friends_corpus.json`)

Raw HTML files are preserved to ensure reproducibility. The `scrape_friends.py` script can be safely interrupted and resumed without loss of previously processed data.

---

## 2. Corpus Format

The corpus is organized at the utterance level, where each speaker turn is treated as a separate unit.

Each transcript record contains the following fields:

- `season`  
- `episode`  
- `title`  
- `speaker`  
- `line`  
- `prev_speaker`  
- `next_speaker`  
- `humor` (to be annotated, not yet included in the corpus)  
- `contextual_info` (to be annotated, not yet included in the corpus)

The corpus is stored in JSON format, which preserves hierarchical metadata and supports computational analysis. Intermediate TSV files may be used during preprocessing and validation. Raw transcripts are stored separately to maintain transparency and allow full reproduction of the processing pipeline.

---

## 3. Corpus Size

| Item | Value |
|------|-------|
| Episodes scraped | 232 (Some combined as “12–13”) |
| Total utterances | 65,728 |
| Unique speakers | 788 |
| Total words (estimated) | 887,044 |
| Output file | `friends_corpus.json` |

---

## 4. Preprocessing and Cleaning

Raw HTML transcripts from [fangj.github.io/friends](https://fangj.github.io/friends/) vary in markup style across seasons. The pipeline normalises them into a consistent `{speaker, line}` format via the following steps:

- **Multi-format parsing**: Three strategies cover the formats found across seasons: bold-tag parsing (`<b>Speaker:</b>`, S1–S8), all-caps plain-text matching (`SPEAKER: line`, parts of S2), and mixed-case plain-text matching (`Speaker: line`, S9–S10). All three run on every episode, and the one returning the most utterances is kept.  

- **Speaker normalisation**: Whitespace is collapsed, and all-caps names are converted to Title Case. Shorthand codes from some S2 transcripts are expanded to canonical names (e.g., `MNCA` → `Monica`, `CHAN` → `Chandler`). Speaker tokens matching production-credit keywords (`SCENE`, `DIRECTED`, `WRITTEN`, etc.) are discarded.  

- **Unicode normalisation**: Smart quotes and Windows-1252 artefacts are mapped to plain ASCII (`’` → `'`, `“`/`”` → `"`, `–`/`—` → `-`) before parsing.  

- **Line cleaning**: Embedded newlines and tabs are replaced with a single space, and empty lines are dropped.  

- **Context enrichment**: `prev_speaker` and `next_speaker` are derived after all cleaning, so neighbours reflect only valid utterances.

---

## 5. Known Issues

- **Data authenticity**: The transcript is scraped from https://fangj.github.io/friends/, a website maintained by a group of *Friends* fans. Although we have manually checked a small portion of the contents, we cannot ensure the transcript is 100% original and free from errors.  

- **Mixed content of data**: The corpus includes a mix of stage cues and spoken dialogues. Stage cues are enclosed in parentheses or brackets. Users of this corpus should exercise caution by verifying whether the content is a line of dialogue.  

- **Loss of multimodal context**: Humor realized through visual elements such as physical comedy, facial expressions, or actors' delivery is not captured. The analysis is therefore limited to textual information.

---

## 6. Storage and Reproducibility

The corpus construction process is fully reproducible:

- Raw HTML files are cached in `data/raw/index.html`  
- Processed per-episode files are stored in `data/episodes`

The entire corpus can be reproduced by running:

```bash
python scrape_friends.py -o friends_corpus.json