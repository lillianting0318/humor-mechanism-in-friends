# Ensemble (Max-Confidence: TF-IDF+LR + DistilBERT)

- Train size: 1160
- Dev size: 193
- Test size: 194

## Model Selection Stats (Dev)

- LR chosen: 0 times
- DistilBERT chosen: 193 times
- LR avg max confidence: 0.200
- BERT avg max confidence: 0.790

## Evaluation on Dev Dataset

**Macro F1: 0.199**

**Weighted F1: 0.623**

**Macro AUC (OVR): 0.673**

```text
                  precision    recall  f1-score   support

            none      0.772     0.858     0.813       134
           other      0.318     0.467     0.378        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.000     0.000     0.000        12
self-deprecating      0.000     0.000     0.000         4
  teasing/banter      0.000     0.000     0.000        12

        accuracy                          0.668       193
       macro avg      0.182     0.221     0.199       193
    weighted avg      0.585     0.668     0.623       193
```

## Confusion Matrix (rows=true, cols=predicted)

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[115  19   0   0   0   0]
 [ 16  14   0   0   0   0]
 [  1   0   0   0   0   0]
 [  9   3   0   0   0   0]
 [  2   2   0   0   0   0]
 [  6   6   0   0   0   0]]
```
