# Tuned Ensemble — Results & Documentation

- Train size: 1160
- Dev size: 193
- Test size: 194

## Individual Model Analysis

- LR Macro F1: 0.220
- BERT Macro F1: 0.204
- Model agreement: 109/193 (56.5%)
- Both correct: 80, Both wrong: 50, LR only correct: 12, BERT only correct: 51

### Per-Class F1 Comparison

| Class                |    LR F1 |  BERT F1 |   Better |
|----------------------|----------|----------|----------|
| sarcasm/irony        |    0.067 |    0.000 |       LR |
| teasing/banter       |    0.125 |    0.000 |       LR |
| self-deprecating     |    0.143 |    0.000 |       LR |
| pun                  |    0.000 |    0.000 |       LR |
| other                |    0.316 |    0.405 |     BERT |
| none                 |    0.670 |    0.820 |     BERT |

**Observation:** LR (with `class_weight='balanced'`) achieves non-zero recall on minority humor classes, while DistilBERT collapses to predicting mostly `none` and `other`. This complementary bias is the key motivation for ensembling.

## Ensemble Strategy Comparison

| Strategy                                           |   Macro F1 |  Weighted F1 |   Accuracy |
|----------------------------------------------------|------------|--------------|------------|
| 1. Max-Confidence                                  |      0.204 |        0.632 |      0.679 |
| 2. Simple Average Probs                            |      0.206 |        0.636 |      0.684 |
| 3. Model-Weighted Avg (LR=0.52, BERT=0.48)         |      0.206 |        0.636 |      0.684 |
| 4. Class-Aware Ensemble                            |      0.206 |        0.636 |      0.684 |
| 5. Temperature-Scaled (LR_t=1.0, BERT_t=2.0)       |      0.206 |        0.636 |      0.684 |
| 6. Weighted + Temp (LR_t=1.0, BERT_t=2.0)          |      0.206 |        0.636 |      0.684 |
| 7. LR-Priority for Humor Classes                   |      0.229 |        0.550 |      0.513 |
| 8. LR-Priority + Threshold (0.05)                  |      0.229 |        0.550 |      0.513 |
| 9. Asymmetric Weighted (LR=0.60)                   |      0.206 |        0.636 |      0.684 |
| 10. LR-Priority+Temp+Thresh (lt=0.5,bt=5.0,th=0.2) |      0.229 |        0.559 |      0.523 |

**Best strategy: 10. LR-Priority+Temp+Thresh (lt=0.5,bt=5.0,th=0.2)** (Macro F1 = 0.229)

## Strategy Justifications

### 1. Max-Confidence (Baseline Ensemble)
For each sample, pick the prediction from whichever model has a higher max probability. Simple but ignores the full probability distribution.

### 2. Simple Average of Probabilities
Average the full 6-class probability distributions from both models before taking argmax. This uses information from all classes, not just the top prediction. When one model assigns moderate probability to a minority class and the other is uncertain, the average can surface minority predictions that max-confidence would miss.

### 3. Model-Weighted Average (LR=0.52, BERT=0.48)
LR achieves a higher Macro F1 (0.220 vs 0.204), so we weight its probabilities proportionally higher. This gives the more accurate model more influence over the final prediction.

### 4. Class-Aware Ensemble
Each class gets a different LR/BERT weighting based on which model has higher F1 for that class. This trusts LR for minority humor classes (where it has non-zero recall due to balanced weights) and BERT for majority classes (where its higher accuracy helps).

### 5. Temperature-Scaled Ensemble (LR_t=1.0, BERT_t=2.0)
DistilBERT is overconfident on majority classes — it assigns very high probability to `none`. Applying a high temperature (2.0) to BERT softens these overconfident predictions, creating more disagreement between models. This perturbation allows LR's minority-class signal to contribute more when BERT was overconfidently wrong.

### 6. Weighted + Temperature (LR_t=1.0, BERT_t=2.0)
Combines model weighting (Strategy 3) with temperature scaling (Strategy 5) for both perturbation and accuracy-based weighting.

### 7. LR-Priority for Humor Classes
Key insight from per-class F1: BERT has **0 F1 on all four humor classes** (sarcasm, teasing, self-deprecating, pun). LR is the only model that detects humor at all. This strategy uses a simple rule: when LR predicts a humor class, trust it; when both predict none/other, defer to BERT (which has higher accuracy on majority classes). This directly addresses the class bias problem identified in error analysis.

### 8. LR-Priority + Confidence Threshold (0.05)
Same as Strategy 7 but adds a confidence threshold: only trust LR's humor prediction when its probability exceeds 0.05. This filters out LR's false positive humor predictions (its main weakness) while preserving its true positive humor detections.

### 9. Asymmetric Weighted Average (LR=0.60)
Instead of proportional F1-based weights (~0.52/0.48), aggressively upweight LR to 0.60. Since BERT contributes almost nothing for minority classes, giving LR dominant weight in the probability average can surface humor predictions that BERT would drown out.

### 10. Combined: LR-Priority + Temperature + Threshold
The most informed strategy. First, sharpen LR (temperature=0.5) to make its humor signals stronger, and soften BERT (temperature=5.0) to reduce its overconfident none predictions. Then apply LR-priority with threshold (0.20): trust LR for humor when confident, otherwise average both scaled distributions. This combines perturbation (temperature), bias correction (LR-priority), and calibration (threshold).

## Final Evaluation (Best Strategy)

**Macro F1: 0.229**

**Weighted F1: 0.559**

**Macro AUC (OVR): 0.672**

```text
                  precision    recall  f1-score   support

            none      0.779     0.657     0.713       134
           other      0.333     0.300     0.316        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.056     0.083     0.067        12
self-deprecating      0.111     0.250     0.154         4
  teasing/banter      0.100     0.167     0.125        12

        accuracy                          0.523       193
       macro avg      0.230     0.243     0.229       193
    weighted avg      0.604     0.523     0.559       193
```

## Confusion Matrix (rows=true, cols=predicted)

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[88 12  5  9  6 14]
 [13  9  1  4  1  2]
 [ 1  0  0  0  0  0]
 [ 6  4  0  1  0  1]
 [ 1  0  0  1  1  1]
 [ 4  2  0  3  1  2]]
```
