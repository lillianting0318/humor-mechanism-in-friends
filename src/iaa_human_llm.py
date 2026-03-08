import json
from collections import Counter
from sklearn.metrics import cohen_kappa_score, confusion_matrix, classification_report

INPUT_FILE = "friends_annotated_llm.json"


def normalize_label(label):
    if label is None:
        return None
    return str(label).strip().lower()


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    human_labels = []
    llm_labels = []
    kept_items = []

    for item in data:
        human = normalize_label(item.get("annotation_tag"))
        llm = normalize_label(item.get("llm_prediction"))

        if human is None or llm is None:
            continue

        human_labels.append(human)
        llm_labels.append(llm)
        kept_items.append(item)

    if not human_labels:
        print("No valid human/LLM label pairs found.")
        return

    matches = sum(h == l for h, l in zip(human_labels, llm_labels))
    observed_agreement = matches / len(human_labels)

    kappa = cohen_kappa_score(human_labels, llm_labels)

    labels = sorted(set(human_labels) | set(llm_labels))
    cm = confusion_matrix(human_labels, llm_labels, labels=labels)

    print("=== Human vs LLM Inter-Annotator Agreement ===")
    print(f"Compared items: {len(human_labels)}")
    print(f"Observed agreement: {observed_agreement:.4f}")
    print(f"Cohen's Kappa: {kappa:.4f}")

    print("\n=== Label Distribution ===")
    print("Human labels:")
    for label, count in Counter(human_labels).items():
        print(f"  {label}: {count}")

    print("LLM labels:")
    for label, count in Counter(llm_labels).items():
        print(f"  {label}: {count}")

    print("\n=== Confusion Matrix ===")
    print("Labels:", labels)
    print(cm)

    print("\n=== Classification Report ===")
    print(classification_report(human_labels, llm_labels, labels=labels, zero_division=0))

    print("\n=== Sample Disagreements ===")
    shown = 0
    for item, human, llm in zip(kept_items, human_labels, llm_labels):
        if human != llm:
            print(f"\nSeason {item.get('season')} Episode {item.get('episode')}")
            print(f"Speaker: {item.get('speaker')}")
            print(f"Line: {item.get('line')}")
            print(f"Human: {human}")
            print(f"LLM:   {llm}")
            shown += 1
        if shown >= 10:
            break


if __name__ == "__main__":
    main()