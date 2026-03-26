# COLX 581 Sprint 1

## Teamwork contract update

- everyone should suggest at least 1 change  
- confirm the final version

## Task definition

- Input: utterance only / with context?
- Output: label  
- Final decision: utterance only

## Data split strategy

- Episode-level split  
- Annotated data: 1.5 episodes for first four season (1.5\*4=6 episodes)  
- Final split:
  - train:  4 episodes  
  - dev: 1 episode  
  - test: 1 episode  
- Backup  
  - five-utterances-level split

## Baseline model (one neural, one traditional?)

- Traditional:\_\_\_\_\_\_  
- Neural: DistilBERT

## Evaluation metric

- Accuracy?  
- Macro F1?  
- Others  
- Final decision: Macro F1  

## Work allocation (& writeup.md)

- Infinity: Data split (3/27) & Evaluation Metrics (4/1) & Training pipeline writeup
- Lillian: Model 2 (Neural) (3/30)  
- Agnes: Results & Error Analysis (4/3)

## Output structure

   581\_Sprint\_1/  
   ├── data\_split/  
   ├── models/  
   ├── results/  
   ├── writeup.md

Deadline: 4/4 11:59pm