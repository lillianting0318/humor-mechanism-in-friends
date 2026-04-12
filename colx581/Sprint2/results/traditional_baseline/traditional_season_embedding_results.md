# Traditional Baseline (season version, speaker + line TF-IDF + MPNet embeddings, best C=0.6) 

- Train size: 1160
- Dev size: 193
- Features: speaker + current line (TF-IDF) + current line (MPNet embedding)
- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)
- Classifier: Logistic Regression (C=0.6, class_weight='balanced')

## Hyperparameter Tuning (C)

### Coarse Search

| C | Macro F1 |
|---|---|
| 0.01 | 0.268 |
| 0.05 | 0.296 |
| 0.1 | 0.299 |
| 0.5 | 0.326 |
| 1.0 | 0.312 |
| 5.0 | 0.245 |

Best coarse C: 0.5

### Fine Search

| C | Macro F1 |
|---|---|
| 0.1 | 0.299 |
| 0.2 | 0.303 |
| 0.3 | 0.320 |
| 0.4 | 0.325 |
| 0.5 | 0.326 |
| 0.6 | 0.334 |
| 0.7 | 0.334 |
| 0.8 | 0.314 |
| 1.0 | 0.312 |

Best final C: 0.6

## Label Distribution in Train Dataset


Total samples: 1160
| Tag | Count | Percentage |
|---|---|---|
| none | 803 | 69.2% |
| other | 184 | 15.9% |
| teasing/banter | 73 | 6.3% |
| sarcasm/irony | 69 | 5.9% |
| self-deprecating | 23 | 2.0% |
| pun | 8 | 0.7% |

## Evaluation on Dev Dataset

**Macro F1: 0.3337**

```text
                  precision    recall  f1-score   support

            none      0.867     0.731     0.794       134
           other      0.381     0.533     0.444        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.250     0.250     0.250        12
self-deprecating      0.333     0.250     0.286         4
  teasing/banter      0.174     0.333     0.229        12

        accuracy                          0.632       193
       macro avg      0.334     0.350     0.334       193
    weighted avg      0.695     0.632     0.656       193
```

