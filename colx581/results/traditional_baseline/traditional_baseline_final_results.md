# Traditional Baseline (speaker + line, word TF-IDF, C=0.1)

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

**Macro F1: 0.220**

```text
                  precision    recall  f1-score   support

            none      0.817     0.567     0.670       134
           other      0.261     0.400     0.316        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.056     0.083     0.067        12
self-deprecating      0.100     0.250     0.143         4
  teasing/banter      0.100     0.167     0.125        12

        accuracy                          0.477       193
       macro avg      0.222     0.245     0.220       193
    weighted avg      0.620     0.477     0.529       193
```

## Confusion Matrix (rows=true, cols=predicted)

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[76 23  5  9  7 14]
 [10 12  1  4  1  2]
 [ 1  0  0  0  0  0]
 [ 2  8  0  1  0  1]
 [ 1  0  0  1  1  1]
 [ 3  3  0  3  1  2]]
```
