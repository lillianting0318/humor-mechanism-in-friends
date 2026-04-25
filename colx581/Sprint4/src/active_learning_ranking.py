import json
import numpy as np

with open("colx581/Sprint4/data/bootstrap/pseudo_labeled_400.json") as f:
    data = json.load(f)

for item in data:
    probs = np.array(item["probs"])
    sorted_probs = np.sort(probs)[::-1]
    # Margin sampling: smaller margin = more uncertain = prioritize for manual annotation
    item["al_score"] = float(sorted_probs[0] - sorted_probs[1])

# Sort ascending: smallest margin (most uncertain) first
ranked = sorted(data, key=lambda x: x["al_score"])

# Cut subsets by percentage (out of 400 examples)
thresholds = {"5pct": 20, "10pct": 40, "15pct": 60, "20pct": 80}

for name, n in thresholds.items():
    subset = ranked[:n]
    with open(f"colx581/Sprint4/data/active_learning/to_annotate_{name}.json", "w") as f:
        json.dump(subset, f, indent=2, ensure_ascii=False)

# Save full ranked data
with open("colx581/Sprint4/data/active_learning/active_learning_ranked.json", "w") as f:
    json.dump(ranked, f, indent=2, ensure_ascii=False)

print(f"Most uncertain (lowest margin): {ranked[0]['al_score']:.4f}")
print(f"Most confident (highest margin): {ranked[-1]['al_score']:.4f}")