# Traditional Baseline (episode version, TF-IDF (speaker + line) + MPNet embeddings (prev_line + line), best C=8.0) 

- Train size: 1189
- Dev size: 129
- Features: speaker + current line (TF-IDF) + current line + previous line (MPNet embedding)
- Transfer model: all-mpnet-base-v2 (frozen sentence encoder)
- Classifier: Logistic Regression (C=8.0, class_weight='balanced')

## Hyperparameter Tuning (C)

### Coarse Search

| C | Macro F1 |
|---|---|
| 0.01 | 0.195 |
| 0.03 | 0.221 |
| 0.05 | 0.233 |
| 0.1 | 0.201 |
| 0.3 | 0.224 |
| 0.5 | 0.219 |
| 1.0 | 0.224 |
| 3.0 | 0.223 |
| 5.0 | 0.235 |
| 10.0 | 0.252 |

Best coarse C: 10.0

### Fine Search

| C | Macro F1 |
|---|---|
| 5.0 | 0.235 |
| 8.0 | 0.255 |
| 10.0 | 0.252 |
| 15.0 | 0.221 |
| 20.0 | 0.224 |

Best final C: 8.0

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

**Macro F1: 0.2546**

```text
                  precision    recall  f1-score   support

            none      0.741     0.537     0.623        80
           other      0.186     0.364     0.246        22
             pun      0.000     0.000     0.000         4
   sarcasm/irony      0.231     0.375     0.286         8
self-deprecating      0.250     0.333     0.286         3
  teasing/banter      0.091     0.083     0.087        12

        accuracy                          0.434       129
       macro avg      0.250     0.282     0.255       129
    weighted avg      0.520     0.434     0.461       129
```

