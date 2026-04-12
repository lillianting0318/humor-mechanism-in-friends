# Traditional Baseline (speaker + prev_line + line)

- Train size: 1189
- Dev size: 129

**Macro F1: 0.234**

```text
                  precision    recall  f1-score   support

            none      0.755     0.463     0.574        80
           other      0.276     0.364     0.314        22
             pun      0.000     0.000     0.000         4
   sarcasm/irony      0.154     0.250     0.190         8
self-deprecating      0.111     0.333     0.167         3
  teasing/banter      0.120     0.250     0.162        12

        accuracy                          0.395       129
       macro avg      0.236     0.277     0.234       129
    weighted avg      0.539     0.395     0.440       129
```

