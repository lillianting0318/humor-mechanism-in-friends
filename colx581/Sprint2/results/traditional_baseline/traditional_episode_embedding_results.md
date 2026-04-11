# Traditional Baseline (episode version: speaker + line TF-IDF + line MPNet embeddings, best C=6.0) 

- Train size: 1189
- Dev size: 129
- Features: speaker + current line (TF-IDF) + current line (MPNet embedding)
- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)
- Classifier: Logistic Regression (C=6.0, class_weight='balanced')

## Hyperparameter Tuning (C)

### Coarse Search

| C | Macro F1 |
|---|---|
| 0.01 | 0.149 |
| 0.05 | 0.164 |
| 0.1 | 0.156 |
| 0.5 | 0.161 |
| 1.0 | 0.171 |
| 5.0 | 0.178 |

Best coarse C: 5.0

### Fine Search

| C | Macro F1 |
|---|---|
| 2.0 | 0.171 |
| 3.0 | 0.178 |
| 4.0 | 0.174 |
| 5.0 | 0.178 |
| 6.0 | 0.179 |
| 8.0 | 0.177 |
| 10.0 | 0.176 |

Best final C: 6.0

## Label Distribution in Train Dataset


Total samples: 1189
| Tag | Count | Percentage |
|---|---|---|
| none | 812 | 68.3% |
| other | 202 | 17.0% |
| teasing/banter | 80 | 6.7% |
| sarcasm/irony | 67 | 5.6% |
| self-deprecating | 24 | 2.0% |
| pun | 4 | 0.3% |

## Evaluation on Dev Dataset

**Macro F1: 0.1789**

```text
                  precision    recall  f1-score   support

            none      0.756     0.775     0.765        80
           other      0.103     0.136     0.118        22
             pun      0.000     0.000     0.000         4
   sarcasm/irony      0.000     0.000     0.000         8
self-deprecating      0.000     0.000     0.000         3
  teasing/banter      0.222     0.167     0.190        12

        accuracy                          0.519       129
       macro avg      0.180     0.180     0.179       129
    weighted avg      0.507     0.519     0.512       129
```

