# COLX_581 & COLX_523_Project: Humor Mechanism in the TV Sitcom Friends

**Team Members:** Agnes Tseng, Lillian Ting, Infinity Fu, Vincent Yi
University of British Columbia

## Introduction

In this project, we aim to build a corpus from the television sitcom
Friends, focusing on how humor is realized in multi-speaker
conversational contexts. The corpus will be derived from episode
transcripts and organized at the utterance level, where each speaker's
turn is treated as a separate unit. During preprocessing, we will
preserve key structural information from the original transcripts,
including speaker identity, season and episode numbers, and turn order.
Where available, we will also retain useful non-dialogue information
such as stage directions. This structured representation will allow the
corpus to be searched and analyzed not only by text content, but also by
conversational context.

Humor mechanisms<sup>[1][2]</sup> refer to the discourse and pragmatic
strategies through which an utterance becomes humorous. In
conversational sitcom dialogue, these mechanisms are characterized by
their functions, such as: - Sarcasm / irony<sup>[3]</sup> - Teasing /
banter (playful, often face-threatening<sup>[4]</sup> targeting of a
conversational partner) - Wordplay (punning, ambiguity) -
Incongruity<sup>[5]</sup> (humor arising from an unexpected shift in
meaning, topic, or social expectation) - Misunderstanding /
miscommunication - Self-deprecation - etc.

They are of particular interest because a single line may rely on more
than one strategy, and mechanisms can be treated as potentially
multi-label categories, grounded in both the utterance and the
surrounding conversational context (e.g., prior turns, character
relationships, and stage directions).

The main goal of this corpus is to support computational and
corpus-based analysis of humor in dialogue. Humor in sitcoms is often
context-dependent and relies on interpersonal pragmatic cues. Compared
with datasets that focus on isolated jokes, sitcom transcripts provide
recurring characters and sustained conversational interactions, which
makes them well-suited for studying how humor functions in discourse. We
plan to annotate humor mechanisms at the utterance level, which will
make the corpus useful for exploratory linguistic analysis as well as
for training and evaluating humor detection models.

## Repo Structure
The project repository is organized as follows:

- `data/`
  - `annotations/`
    - `annotation_infinity.json`
    - `annotator_agnes.json`
    - `annotator_lillian.json`
    - `annotator_vincent.json`
    - `friends_annotated_llm.json`: Combined annotation file with labels from LLM and human annotators.
  - `corpus/`
    - `friends_corpus.json`
  - `episodes/`: Processed transcripts grouped by episode.
  - `pilot_annotations/`
    - `friends_s1_annotated.json`
  - `raw/`
    - `episodes/`: Raw scraped episode transcripts.
    - `index.html`: Source index page used during scraping.
  - `friends_transcripts.tsv`
  - `friends_transcripts.csv`

- `Annotation_Tools/`: Tools used during the annotation process.
  - `annotation_tool.jsx`: React-based annotation interface.
  - `user_manual.pdf`: Guide for annotators.

- `documentation/`: Project documentation, including the proposal and planning materials.
  - `Project_Proposal.md`
  - `Teamwork_Contract.md`
  - `corpus_README.md`
  - `corpus_algorithm.md`
  - `Annotation_Guideline.md`
  - `Annotation_Plan.md`
  - `iaa_analysis.md`
  - `Annotation_Writeup.md`
  - `interface_plan.md`
  - `frontend_readme.md`
  - `img/`: Screenshots and figures used in documentation.
    - `mockup_of_interface_1.png`
    - `mockup_of_interface_2.png`

- `src/`: Core source code for the project.
  - `backend/`: FastAPI backend server.
    - `main.py`: API entry point.
    - `search.py`: Dialogue search logic.
    - `data_loader.py`: Loads corpus and annotation data.
  - `frontend/`: Web interface for exploring the corpus.
    - `homepage.html`: Landing page interface.
    - `homepage.js`: Homepage search logic.
    - `search.html`: Search results interface.
    - `search.js`: Result rendering and pagination.
    - `style.css`: Global styling for the interface.
    - `img/`: Images used by the frontend.
  - `iaa_human_llm.py`: Script for inter-annotator agreement analysis.
  - `merge_annotations.py`: Merges annotations from multiple annotators.
  - `scrape_friends.py`: Script used to scrape Friends transcripts.
  - `scraper.py`: Supporting scraping utilities.
  - `demo_interface.html`: Prototype interface used in early development.

- `LICENSE`

- `README.md`: Project overview and setup instructions.

- `.gitignore`

- `colx581`: All the required files that related to COLX581. And details are under the section COLX_581

## Data Source

Our corpus is constructed from multiple sources of Friends television
transcripts.

1.  Primary transcript source (to be scraped by us): We will collect
    episode transcripts of Friends through our own web scraper from
    publicly available transcript websites, such as:

    -   <https://fangj.github.io/friends/>

    -   <https://www.livesinabox.com/friends/>

    These websites provide full episode transcripts organized by season
    and episode. We wrote a scraper for the 1<sup>st</sup> website, and
    it seemed to work well.

2.  Existing structured corpus (secondary source):

    We also make use of the structured Friends dataset available in:
    Character Mining Repository:

    -   <https://github.com/emorynlp/character-mining>

    ConvoKit Friends Corpus documentation:

    -   <https://convokit.cornell.edu/documentation/friends.html>

The Character Mining repository provides multi-party dialogue data
derived from Friends, including speaker identity and conversational
structure. The ConvoKit Friends Corpus offers a processed conversational
format suitable for computational analysis. For the POC stage, we use a
structured TSV export to simplify episode-level filtering and
validation. The original transcripts collected via web scraping will be
preserved separately in plain text or HTML format to maintain
reproducibility.

## Corpus Description

Our corpus consists of English dialogue transcripts from the American
television sitcom Friends (NBC, 1994–2004), created by David Crane and
Marta Kauffman and written by professional television scriptwriters. The
texts are scripted but represent informal, spoken American English. In
terms of genre and register, the corpus belongs to situation comedy
dialogue, characterized by colloquial language, rapid turn-taking,
sarcasm, exaggeration, and humor-driven interaction.

The texts focus on the daily lives, friendships, romantic relationships,
and workplace experiences of six main characters living in New York
City. Each document corresponds to one episode (236 episodes in total),
and transcripts typically range from approximately 5,000 to 10,000
words. The corpus is organized at the utterance level, preserving
metadata such as season and episode numbers, speaker identity, and turn
order to support discourse and computational analysis of humor.

## Corpus Scope

In this project, we aim to collect all available episode transcripts
from the selected sources. During preprocessing, we will focus primarily
on spoken dialogues and exclude or mark non-dialogue content, such as
scene descriptions, when appropriate. The filtering pipeline will
include: - Removing formatting artifacts - Segmenting transcripts into
speaker-level utterances - Normalizing speaker names - Preserving
conversational order

Based on preliminary estimates (236 episodes x \~3,000 to 4,000 words),
the resulting corpus is expected to contain approximately 800,000 to
1,000,000 words, which is comparable in scale to the Brown corpus.

## Corpus Structure

The corpus follows the natural structure of the Friends transcripts, and
we will preserve this structure during preprocessing so that
conversational context is maintained.

At the document level, we will record basic episode information,
including: - Season number - Episode number - Episode title

At the utterance level, each dialogue turn will include: - Speaker
name - Utterance text - Turn order within the episode - Humor annotation
label (to be annotated)

Because Friends features recurring characters and multi-party
conversations, keeping this structure allows us to examine both language
use and interaction patterns across different speakers and episodes.

## Initial Annotation Plan

The main annotation task for this project is humor mechanism
classification at the utterance level. Instead of simply labeling
whether a line is funny, we will focus on capturing how humor is being
produced in its conversational context. The initial set of humor
categories includes: - Sarcasm or irony - Wordplay or pun - Teasing or
banter - Self-deprecating humor - Situational humor - Non-humorous

These categories are preliminary and may be adjusted after we review a
sample of the data in the annotation process. All team members will
participate in the manual annotation. We expect to annotate
approximately 1,000 utterances in total (about 250 per member), which
should provide a reasonable amount of labeled data while keeping the
workload balanced.

## Storage Format

The processed corpus will be stored in JSON format, as it handles
hierarchical metadata well and is easy to work with in downstream
analysis. Each utterance will be saved as a structured record that
includes episode information, speaker identity, the utterance text, and
the annotations. During early processing and validation, we may use
intermediate TSV exports for convenience, but JSON will remain the
primary format for the final corpus. The raw transcripts will be kept
separately in plain text (or original HTML) to ensure transparency and
reproducibility.

## Research Interest and Application

This corpus is valuable because humor in multi-party dialogue is still
less studied than sentence-level sentiment or joke datasets. By focusing
on conversational humor in a well-known sitcom, the corpus makes it
possible to examine how pragmatic humor strategies play out across
turns, speakers, and social contexts. The dataset may support a range of
applications, such as: Computational humor detection Dialogue
understanding and modeling Analysis of sarcasm and pragmatic inference
Character-specific language profiling Training or evaluation data for
chatbots or conversational AI systems More broadly, the corpus can serve
as a structured resource for exploring how humor interacts with
discourse context in multi-speaker conversations.

## Copyright Acknowledgement

This project uses data from the Friends TV series, which is owned by
Warner Bros. and NBC. The dialogue corpus was extracted and annotated
for educational and research purposes as part of a coursework for
COLX523 Advanced Corpus Linguistics at University of British Columbia.
All annotations are original work, but the underlying television content
remains the intellectual property of its copyright holders.

## Run with Docker

From the project root:

```bash
docker compose up
```
Then open:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

## Reference:

[1] Raskin, V. (1985). Semantic theory of humor. In Semantic mechanisms
of humor (pp. 99–147). Springer.
<https://doi.org/10.1007/978-94-009-6472-3_4>

[2] Norrick, N. R. (2003). Issues in conversational joking. Journal of
Pragmatics, 35(9), 1333–1359.
[https://doi.org/10.1016/S0378-2166(02)00180-7](https://doi.org/10.1016/S0378-2166(02)00180-7){.uri}

[3] Dynel, M. (2023). Irony and humor. In R. W. Gibbs, Jr., & H. L.
Colston (Eds.), The Cambridge handbook of irony and thought (pp.
237–254). Cambridge University Press.
<https://doi.org/10.1017/9781108974004.01>

[4] Brown, P., & Levinson, S. C. (1987). Politeness: Some universals in
language usage. Cambridge University Press.

[5 ]Katz, B. F. (1993). A neural resolution of the
incongruity-resolution and incongruity theories of humour. Connection
Science, 5(1), 59–75. <https://doi.org/10.1080/09540099308915685>

### COLX_581 Sprints
The structure of the colx581 folder: 
``` text
colx581
├───Sprint1
│   ├───data
│   │       dev.csv
│   │       dev.json
│   │       test.csv
│   │       test.json
│   │       train.csv
│   │       train.json
│   │
│   ├───models
│   │       ablation.py
│   │       distilbert_tag.py
│   │       traditional_baseline_final.py
│   │       traditional_baseline_initial.py
│   │
│   ├───results
│   │   ├───distilbert_tag
│   │   │       dev_results.json
│   │   │       distilbert_tag_dev_results.md
│   │   │       error_analysis.md
│   │   │       test_results.json
│   │   │
│   │   └───traditional_baseline
│   │           ablation_results.md
│   │           error_analysis.md
│   │           traditional_baseline_final_errors.md
│   │           traditional_baseline_final_results.md
│   │           traditional_baseline_initial_errors.md
│   │           traditional_baseline_initial_results.md
│   │
│   ├───scripts
│   │       data_split.py
│   │       error_analysis.py
│   │       eval_metrics.py
│   │
│   └───writeups
│           sprint_1.tex
│
└───Sprint2
    ├───data
    │   │   dev.csv
    │   │   dev.json
    │   │   test.csv
    │   │   test.json
    │   │   train.csv
    │   │   train.json
    │   │
    │   └───data_split_by_episode
    │           dev.csv
    │           dev.json
    │           test.csv
    │           test.json
    │           train.csv
    │           train.json
    │
    ├───models
    │       distilbert.py
    │       distilbert_context.py
    │       ensemble.py
    │       ensemble_tuned.py
    │       sentence_embedding_lr.py
    │       traditional_episode.py
    │       traditional_episode_context.py
    │       traditional_episode_context_embedding.py
    │       traditional_episode_embedding.py
    │       traditional_season_embedding.py
    │
    ├───results
    │   ├───distilbert_context_episode
    │   │       dev_results.json
    │   │       test_predictions.json
    │   │       test_results.json
    │   │
    │   ├───distilbert_context_season
    │   │       dev_results.json
    │   │       test_predictions.json
    │   │       test_results.json
    │   │
    │   ├───ensemble
    │   │       dev_results.json
    │   │       ensemble_dev_errors.md
    │   │       ensemble_dev_results.md
    │   │       test_predictions.json
    │   │       test_results.json
    │   │
    │   ├───ensemble_tuned
    │   │       dev_results.json
    │   │       ensemble_tuned_dev_errors.md
    │   │       ensemble_tuned_dev_results.md
    │   │       test_predictions.json
    │   │       test_results.json
    │   │
    │   ├───sentence_embedding_lr_episode
    │   │       dev_predictions.json
    │   │       dev_results.json
    │   │       test_predictions.json
    │   │       test_results.json
    │   │
    │   └───traditional_baseline
    │           traditional_baseline_episode_context_results.md
    │           traditional_episode_context_embedding_errors.md
    │           traditional_episode_context_embedding_results.md
    │           traditional_episode_embedding_errors.md
    │           traditional_episode_embedding_results.md
    │           traditional_episode_errors.md
    │           traditional_episode_results.md
    │           traditional_season_embedding_errors.md
    │           traditional_season_embedding_results.md
    │
    ├───scripts
    │       data_split_by_episode.py
    │
    └───writeups
            sprint_2.tex
```
