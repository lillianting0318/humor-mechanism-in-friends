# Traditional (episode version, TF-IDF (speaker) + MPNet embeddings (prev_line + line) + POS numeric features + LR, best C=0.1) 

- Train size: 1189
- Dev size: 129
- Features: speaker (TF-IDF) + current line + previous line (MPNet embedding) + POS numeric features 
- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)
- Classifier: Logistic Regression (C=0.1, class_weight='balanced')

## Hyperparameter Tuning (C)

### Coarse Search

| C | Macro F1 |
|---|---|
| 0.01 | 0.178 |
| 0.03 | 0.182 |
| 0.05 | 0.209 |
| 0.1 | 0.247 |
| 0.3 | 0.205 |
| 0.5 | 0.223 |
| 1.0 | 0.233 |
| 3.0 | 0.219 |
| 5.0 | 0.244 |
| 10.0 | 0.204 |

Best coarse C: 0.1

### Fine Search

| C | Macro F1 |
|---|---|
| 0.05 | 0.209 |
| 0.08 | 0.231 |
| 0.1 | 0.247 |
| 0.15 | 0.247 |
| 0.2 | 0.237 |
| 0.3 | 0.205 |

Best final C: 0.1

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

**Macro F1: 0.2469**

```text
                  precision    recall  f1-score   support

            none      0.860     0.537     0.662        80
           other      0.238     0.227     0.233        22
             pun      0.100     0.250     0.143         4
   sarcasm/irony      0.158     0.375     0.222         8
self-deprecating      0.000     0.000     0.000         3
  teasing/banter      0.200     0.250     0.222        12

        accuracy                          0.426       129
       macro avg      0.259     0.273     0.247       129
    weighted avg      0.605     0.426     0.489       129
```

