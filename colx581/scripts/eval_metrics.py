import numpy as np
from collections import Counter
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
)


def evaluate(y_true, y_pred, dev_data=None, save_path=None, print_results=True):
    macro_f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    weighted_f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    report = classification_report(y_true, y_pred, digits=3, zero_division=0)

    labels_order = sorted(set(y_true + y_pred))
    cm = confusion_matrix(y_true, y_pred, labels=labels_order)

    # error analysis
    errors = []
    if dev_data is not None:
        errors = [
            (dev_data[i], y_true[i], y_pred[i])
            for i in range(len(y_true))
            if y_true[i] != y_pred[i]
        ]

    # error breakdown by confusion pair
    error_pairs = Counter((true, pred) for _, true, pred in errors)

    if print_results:
        print("\n" + "-" * 60)
        print("Evaluation Results")
        print("-" * 60)
        print(f"Macro F1:    {macro_f1:.3f}")
        print(f"Weighted F1: {weighted_f1:.3f}\n")
        print(report)

        print("Confusion Matrix:")
        print("Labels:", labels_order)
        print(cm)

        if errors:
            print(f"\nTotal errors: {len(errors)} / {len(y_true)}")
            print("\nMost common confusion pairs:")
            for (true, pred), count in error_pairs.most_common():
                print(f"  {true} -> {pred}: {count}")

            print(f"\nMisclassified Examples (first 20)")
            print("-" * 60)
            for entry, true_label, pred_label in errors[:20]:
                print(f"Speaker:   {entry.get('speaker', 'N/A')}")
                print(f"Line:      {entry.get('line', 'N/A')}")
                print(f"True:      {true_label}")
                print(f"Predicted: {pred_label}")
                print()

    if save_path:
        _save_results(
            save_path, macro_f1, weighted_f1, report,
            labels_order, cm, errors, error_pairs, len(y_true),
        )

    return {
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "report": report,
        "confusion_matrix": cm,
        "labels": labels_order,
        "errors": errors,
    }


def _save_results(path, macro_f1, weighted_f1, report,
                  labels, cm, errors, error_pairs, total):

    with open(path, "w") as f:
        f.write("# Evaluation Results\n\n")
        f.write(f"**Macro F1: {macro_f1:.3f}**\n\n")
        f.write(f"**Weighted F1: {weighted_f1:.3f}**\n\n")

        f.write("## Classification Report\n\n")
        f.write("```text\n")
        f.write(report)
        f.write("```\n\n")

        f.write("## Confusion Matrix\n\n")
        f.write(f"Labels: {labels}\n\n")
        f.write("```text\n")
        f.write(str(cm) + "\n")
        f.write("```\n\n")

        if errors:
            f.write("## Error Analysis\n\n")
            f.write(f"Total errors: {len(errors)} / {total}\n\n")

            f.write("### Most Common Confusion Pairs\n\n")
            f.write("| True | Predicted | Count |\n")
            f.write("|---|---|---|\n")
            for (true, pred), count in error_pairs.most_common():
                f.write(f"| {true} | {pred} | {count} |\n")

            f.write("\n### Misclassified Examples\n\n")
            for entry, true_label, pred_label in errors:
                f.write(f"Speaker: {entry.get('speaker', 'N/A')}\n\n")
                f.write(f"Line: {entry.get('line', 'N/A')}\n\n")
                f.write(f"True label: {true_label}\n\n")
                f.write(f"Predicted: {pred_label}\n\n")
                f.write("-" * 50 + "\n\n")


def evaluate_multi_seed(train_fn, predict_fn, y_true,
                        seeds=(42, 123, 456, 789, 581),
                        save_path=None, print_results=True):
    macro_scores = []
    weighted_scores = []
    per_seed = []

    for seed in seeds:
        model = train_fn(seed)
        preds = predict_fn(model)

        macro = f1_score(y_true, preds, average="macro", zero_division=0)
        weighted = f1_score(y_true, preds, average="weighted", zero_division=0)

        macro_scores.append(macro)
        weighted_scores.append(weighted)
        per_seed.append({"seed": seed, "macro_f1": macro, "weighted_f1": weighted})

    macro_mean = np.mean(macro_scores)
    macro_std = np.std(macro_scores)
    weighted_mean = np.mean(weighted_scores)
    weighted_std = np.std(weighted_scores)

    if print_results:
        print("\n" + "-" * 60)
        print(f"Multi-Seed Evaluation ({len(seeds)} seeds)")
        print("-" * 60)
        for r in per_seed:
            print(f"  Seed {r['seed']:>5}: macro F1 = {r['macro_f1']:.3f}, weighted F1 = {r['weighted_f1']:.3f}")
        print()
        print(f"  Macro F1:    {macro_mean:.3f} +/- {macro_std:.3f}")
        print(f"  Weighted F1: {weighted_mean:.3f} +/- {weighted_std:.3f}")

    if save_path:
        with open(save_path, "a") as f:
            f.write(f"\n## Multi-Seed Stability ({len(seeds)} seeds)\n\n")
            f.write("| Seed | Macro F1 | Weighted F1 |\n")
            f.write("|---|---|---|\n")
            for r in per_seed:
                f.write(f"| {r['seed']} | {r['macro_f1']:.3f} | {r['weighted_f1']:.3f} |\n")
            f.write(f"\n**Macro F1: {macro_mean:.3f} +/- {macro_std:.3f}**\n\n")
            f.write(f"**Weighted F1: {weighted_mean:.3f} +/- {weighted_std:.3f}**\n\n")

    return {
        "macro_f1_mean": macro_mean,
        "macro_f1_std": macro_std,
        "weighted_f1_mean": weighted_mean,
        "weighted_f1_std": weighted_std,
        "per_seed_results": per_seed,
    }
