# Sprint 4 Bootstrapping Experiments

## Pipeline

### Step 1: Build unlabeled pool

Files:

- `Humor_Mechanism_in_Friends/data/corpus/friends_corpus.json` (full corpus)
- `Humor_Mechanism_in_Friends/data/annotations/friend_annotated.json` (human-labeled data)

I removed annotated examples from the full corpus.

### Step 2: Randomly sample 400 examples

Script:

- `src/bootstraping.py`

Output:

- `data/friends_bootstrap_sample.json`

### Step 3: Pseudo-label with best model

Model:

- DistilBERT + POS multi-task learning

Script:

- `src/bootstrap_inference.py`

Output:

- `data/bootstrap/pseudo_labeled_400.json`

Each record contains:

- predicted label
- probabilities
- confidence score

### Step 4: Analyze pseudo-label distribution

Script:

- `src/check_bootstrap_dist.py`

Result:

- none dominated predictions (85.25%)

### Step 5: Merge with train set

Script:

- `src/merge_bootstrap_train.py`

Generated:

- `data/train_bootstrap_all.json`
- `data/train_bootstrap_conf60.json`
- `data/train_bootstrap_conf80.json`

### Step 6: Retrain model

Script:

- `src/distilbert_mtl.py`

Best result:

| Dataset / Model                             | Dev F1 | Test F1|
|---------------------------------------------|--------|--------|
| DistilBERT+POS (original train set)         | 0.2936 | 0.2086 |
| DistilBERT+POS + Bootstrap (conf >= 0.80)   | 0.2988 | 0.1962 |
| DistilBERT+POS + Bootstrap (all 400 lines)  | 0.2873 | 0.2143 |
