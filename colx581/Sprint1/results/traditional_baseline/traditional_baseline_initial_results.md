# Traditional Baseline (line only, word TF-IDF, C=1.0)

- Train size: 1160
- Dev size: 193

## Label Distribution in Train Dataset

| Tag | Count |
|---|---|
| none | 803 |
| other | 184 |
| teasing/banter | 73 |
| sarcasm/irony | 69 |
| self-deprecating | 23 |
| pun | 8 |

## Evaluation on Dev Dataset

**Macro F1: 0.199**

```text
                  precision    recall  f1-score   support

            none      0.813     0.649     0.722       134
           other      0.288     0.567     0.382        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.000     0.000     0.000        12
self-deprecating      0.000     0.000     0.000         4
  teasing/banter      0.100     0.083     0.091        12

        accuracy                          0.544       193
       macro avg      0.200     0.217     0.199       193
    weighted avg      0.616     0.544     0.566       193
```

## Confusion Matrix (rows=true, cols=predicted)

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[87 28  4  8  1  6]
 [ 9 17  0  2  0  2]
 [ 1  0  0  0  0  0]
 [ 2  9  0  0  0  1]
 [ 2  1  0  1  0  0]
 [ 6  4  0  1  0  1]]
```
