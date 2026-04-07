# Ablation Study with Traditional Baseline

- Train size: 1160
- Dev size: 193

| Features | C | Macro F1 |
|---|---|---|
| line only | 0.01 | 0.204 |
| line only | 0.1 | 0.196 |
| line only | 1.0 | 0.199 |
| line only | 10.0 | 0.185 |
| line only | 50.0 | 0.173 |
| line only | 100.0 | 0.165 |
| speaker + line | 0.01 | 0.193 |
| speaker + line | 0.1 | 0.220 |
| speaker + line | 1.0 | 0.193 |
| speaker + line | 10.0 | 0.180 |
| speaker + line | 50.0 | 0.181 |
| speaker + line | 100.0 | 0.181 |
| line + char ngram | 0.01 | 0.204 |
| line + char ngram | 0.1 | 0.190 |
| line + char ngram | 1.0 | 0.211 |
| line + char ngram | 10.0 | 0.177 |
| line + char ngram | 50.0 | 0.174 |
| line + char ngram | 100.0 | 0.173 |
| speaker + line + char ngram | 0.01 | 0.178 |
| speaker + line + char ngram | 0.1 | 0.178 |
| speaker + line + char ngram | 1.0 | 0.211 |
| speaker + line + char ngram | 10.0 | 0.206 |
| speaker + line + char ngram | 50.0 | 0.183 |
| speaker + line + char ngram | 100.0 | 0.177 |

**Best config:** features = `speaker + line`, C=`0.1`, Macro F1=`0.220`
