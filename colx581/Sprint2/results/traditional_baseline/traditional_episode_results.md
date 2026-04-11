# Traditional Baseline (episode version, speaker + line, word TF-IDF, C=50)

- Train size: 1189
- Dev size: 129

## Label Distribution in Train Dataset

| Tag | Count |
|---|---|
| none | 812 |
| other | 202 |
| teasing/banter | 80 |
| sarcasm/irony | 67 |
| self-deprecating | 24 |
| pun | 4 |

## Evaluation on Dev Dataset

**Macro F1: 0.264**

```text
                  precision    recall  f1-score   support

            none      0.737     0.875     0.800        80
           other      0.409     0.409     0.409        22
             pun      0.000     0.000     0.000         4
   sarcasm/irony      0.125     0.125     0.125         8
self-deprecating      0.000     0.000     0.000         3
  teasing/banter      0.500     0.167     0.250        12

        accuracy                          0.636       129
       macro avg      0.295     0.263     0.264       129
    weighted avg      0.581     0.636     0.597       129
```

## Confusion Matrix (rows=true, cols=predicted)

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[70  7  0  3  0  0]
 [ 9  9  0  2  0  2]
 [ 2  2  0  0  0  0]
 [ 4  3  0  1  0  0]
 [ 3  0  0  0  0  0]
 [ 7  1  0  2  0  2]]
```
