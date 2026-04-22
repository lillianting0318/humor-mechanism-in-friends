# Traditional (season version, TF-IDF(speaker + line) + MPNet embeddings(line) + POS-based numeric features + LR , best C=2.5) 

- Train size: 1160
- Dev size: 193
- Features: speaker + current line (TF-IDF) + current line (MPNet embedding) + POS-based numeric features 
- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)
- Classifier: Logistic Regression (C=2.5, class_weight='balanced')

## Hyperparameter Tuning (C)

### Coarse Search

| C | Macro F1 |
|---|---|
| 0.01 | 0.160 |
| 0.05 | 0.228 |
| 0.1 | 0.223 |
| 0.5 | 0.255 |
| 1.0 | 0.274 |
| 5.0 | 0.258 |

Best coarse C: 1.0

### Fine Search

| C | Macro F1 |
|---|---|
| 1.0 | 0.274 |
| 1.5 | 0.300 |
| 2.0 | 0.310 |
| 2.5 | 0.325 |
| 2.8 | 0.269 |
| 3.0 | 0.272 |
| 4.0 | 0.255 |

Best final C: 2.5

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

**Macro F1: 0.3250**

```text
                  precision    recall  f1-score   support

            none      0.829     0.799     0.814       134
           other      0.342     0.433     0.382        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.273     0.250     0.261        12
self-deprecating      0.500     0.250     0.333         4
  teasing/banter      0.154     0.167     0.160        12

        accuracy                          0.653       193
       macro avg      0.350     0.316     0.325       193
    weighted avg      0.666     0.653     0.657       193
```

