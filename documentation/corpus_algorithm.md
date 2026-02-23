# Algorithm for Corpus Construction

## Goal

The goal of this project is to construct a structured dialogue corpus based on the TV series *Friends*, where each record corresponds to a single utterance. The corpus will preserve conversational structure and metadata (season, episode, speaker identity, and turn order) to support computational and corpus-based analysis of humor mechanisms.

The corpus is designed to enable both manual annotation and interactive search in a future web interface.

---

## Input Data

For initial processing and validation (Sprint 1), we use a structured TSV export derived from the Character Mining Repository.

The relevant columns include:

- `season_id`
- `episode_id`
- `scene_id`
- `utterance_id`
- `speaker`
- `transcript`
- `tokens` (not used in the current stage)

The `tokens` column is not required, as our analysis operates at the utterance level rather than the token level.

### Scraping Feasibility Test (Sprint 1)

Although full web scraping will be implemented in Sprint 2, we conducted a preliminary scraping test to verify that transcript pages can be programmatically accessed and parsed.

The test script retrieves a single episode page and extracts `(speaker, utterance)` pairs based on HTML structure. This confirms that automated corpus expansion via web scraping is feasible.

In Sprint 2, we will implement a web scraper to collect episode transcripts directly from publicly available websites. These transcripts will be stored in their raw HTML or plain text format to ensure reproducibility.

---

## Data Processing Procedure

### Step 1 — Load Source Data

For the structured dataset:

- Load the TSV file using a tab-delimited parser.
- Validate the existence of required columns.

For scraped transcripts (Sprint 2):

- Retrieve episode transcript pages.
- Extract dialogue segments containing `(speaker, utterance)` pairs.

---

### Step 2 — Filter and Segment Data

- Segment transcripts into speaker-level utterances.
- Ensure that each utterance corresponds to one speaker turn.
- Preserve turn order within each episode.

For Sprint 1 POC, a single episode may be extracted to demonstrate functionality.

---

### Step 3 — Normalize Metadata

- Trim whitespace in speaker names.
- Standardize unknown or missing speakers as `"UNKNOWN"`.
- Normalize episode and season identifiers.
- Remove formatting artifacts introduced during scraping.

---

### Step 4 — Clean Utterance Text

- Remove leading and trailing whitespace.
- Collapse repeated whitespace.
- Optionally preserve or mark stage directions separately.

No semantic modification is applied to the original dialogue content.

---

### Step 5 — Structure Each Record

Each utterance is transformed into a structured record containing:

- `season_id`
- `episode_id`
- `scene_id`
- `utterance_id`
- `speaker`
- `utterance`

Future annotation fields (to be added in Sprint 3):

- `humor_label`
- `humor_type`

Each record represents the unit of annotation.

---

### Step 6 — Export Corpus

All structured utterances are written to a JSONL file, where each line corresponds to one utterance.

JSONL is chosen because:

- It supports incremental processing.
- It scales well to large datasets.
- It facilitates filtering and streaming for web applications.

---

## Future Extension (Sprint 2)

When combining scraped transcripts with existing structured data:

- Identify utterances using `(season_id, episode_id, scene_id, utterance_id)` when available.
- If identifiers are inconsistent, use `(speaker, utterance)` hashing to detect duplicates.
- Avoid reprocessing episodes already stored in the corpus.

---

## Reproducibility

- All processing scripts are implemented as standalone `.py` files.
- File paths are passed via command-line arguments.
- No local hard-coded paths are used.
- Raw scraped transcripts are preserved for transparency.

The corpus can be rebuilt by re-running the data processing scripts.