"""
Error Analysis Script for Humor Mechanism Classification
Parses misclassified examples from error markdown files and generates
quantitative + qualitative breakdowns.

Usage:
    python error_analysis.py <error_file.md>
    python error_analysis.py <error_file.md> --output <output_file.md>
"""

import argparse
import re
from collections import Counter


def parse_errors(filepath):
    """Parse error markdown file into list of dicts."""
    with open(filepath) as f:
        text = f.read()

    entries = text.split("--------------------------------------------------")
    errors = []
    for entry in entries:
        speaker_m = re.search(r"Speaker:\s*(.+)", entry)
        line_m = re.search(r"Line:\s*(.+)", entry)
        true_m = re.search(r"True label:\s*(.+)", entry)
        pred_m = re.search(r"Predicted:\s*(.+)", entry)
        if speaker_m and line_m and true_m and pred_m:
            errors.append(
                {
                    "speaker": speaker_m.group(1).strip(),
                    "line": line_m.group(1).strip(),
                    "true": true_m.group(1).strip(),
                    "pred": pred_m.group(1).strip(),
                }
            )
    return errors


def confusion_pair_analysis(errors, out):
    """Most common (true -> predicted) confusion pairs."""
    out.append("## Confusion Pairs\n")
    out.append("| True | Predicted | Count |")
    out.append("|---|---|---|")
    pairs = Counter((e["true"], e["pred"]) for e in errors)
    for (t, p), c in pairs.most_common():
        out.append(f"| {t} | {p} | {c} |")
    out.append("")
    return pairs


def over_under_prediction(errors, out):
    """Which labels are over-predicted (FP) vs under-predicted (FN)."""
    out.append("## Over-Prediction vs Under-Prediction\n")
    fn_counts = Counter(e["true"] for e in errors)
    fp_counts = Counter(e["pred"] for e in errors)
    labels = sorted(set(list(fn_counts.keys()) + list(fp_counts.keys())))

    out.append("| Label | Missed (FN) | Wrong (FP) | Net |")
    out.append("|---|---|---|---|")
    for label in labels:
        fn = fn_counts.get(label, 0)
        fp = fp_counts.get(label, 0)
        out.append(f"| {label} | {fn} | {fp} | {fp - fn:+d} |")
    out.append("")


def speaker_analysis(errors, out):
    """Error breakdown by speaker."""
    out.append("## Errors by Speaker\n")
    speaker_errors = Counter(e["speaker"] for e in errors)

    out.append("| Speaker | Error Count |")
    out.append("|---|---|")
    for speaker, count in speaker_errors.most_common():
        out.append(f"| {speaker} | {count} |")
    out.append("")

    # per-speaker confusion breakdown (top speakers only)
    top_speakers = [s for s, _ in speaker_errors.most_common(6)]
    out.append("### Per-Speaker Confusion (Top 6)\n")
    out.append("| Speaker | Top Confusion Pairs |")
    out.append("|---|---|")
    for speaker in top_speakers:
        sp_errors = [e for e in errors if e["speaker"] == speaker]
        sp_pairs = Counter((e["true"], e["pred"]) for e in sp_errors)
        top_pair = sp_pairs.most_common(3)
        pair_str = ", ".join(f"{t} → {p} ({c})" for (t, p), c in top_pair)
        out.append(f"| {speaker} | {pair_str} |")
    out.append("")


def line_length_analysis(errors, out):
    """Analyze error patterns by utterance length."""
    out.append("## Line Length Analysis\n")
    lengths = [len(e["line"].split()) for e in errors]
    avg_len = sum(lengths) / len(lengths)
    out.append(f"Average words in misclassified lines: **{avg_len:.1f}**\n")

    buckets = [
        ("≤3 words", lambda n: n <= 3),
        ("4–5 words", lambda n: 4 <= n <= 5),
        ("6–10 words", lambda n: 6 <= n <= 10),
        ("11–20 words", lambda n: 11 <= n <= 20),
        (">20 words", lambda n: n > 20),
    ]
    out.append("| Bucket | Count | % of Errors |")
    out.append("|---|---|---|")
    for name, cond in buckets:
        count = sum(1 for l in lengths if cond(l))
        out.append(f"| {name} | {count} | {100 * count / len(errors):.1f}% |")
    out.append("")


def stage_direction_analysis(errors, out):
    """Analyze errors involving parenthetical stage directions."""
    out.append("## Stage Direction (Parenthetical) Analysis\n")
    has_paren = [e for e in errors if "(" in e["line"]]
    out.append(f"Lines with stage directions: **{len(has_paren)} / {len(errors)}** "
               f"({100 * len(has_paren) / len(errors):.1f}%)\n")

    cue_words = ["deadpan", "sarcastic", "sarcastically", "mocking",
                 "scornful", "imitating", "laughing"]
    cue_examples = []
    for e in has_paren:
        line_lower = e["line"].lower()
        found = [w for w in cue_words if w in line_lower]
        if found:
            cue_examples.append((e, found))

    if cue_examples:
        out.append("### Examples Where Stage Direction Could Have Helped\n")
        for e, found in cue_examples:
            out.append(f"- **[{e['speaker']}]** \"{e['line']}\"")
            out.append(f"  - Cue: {found}, True: {e['true']}, Predicted: {e['pred']}")
        out.append("")


def qualitative_analysis(errors, out):
    """Categorized examples for qualitative discussion."""
    out.append("## Qualitative Examples by Error Type\n")

    # 1) sarcasm/irony missed
    sarcasm_missed = [e for e in errors
                      if e["true"] == "sarcasm/irony" and e["pred"] != "sarcasm/irony"]
    out.append(f"### Sarcasm/Irony Missed ({len(sarcasm_missed)} cases)\n")
    for e in sarcasm_missed:
        out.append(f"- **[{e['speaker']}]** \"{e['line']}\" → {e['pred']}")
    out.append("")

    # 2) none -> humor (false positives)
    none_to_humor = [e for e in errors
                     if e["true"] == "none" and e["pred"] != "none"]
    out.append(f"### None Misclassified as Humor ({len(none_to_humor)} cases)\n")
    for e in none_to_humor[:15]:
        out.append(f"- **[{e['speaker']}]** \"{e['line']}\" → {e['pred']}")
    if len(none_to_humor) > 15:
        out.append(f"\n*... and {len(none_to_humor) - 15} more*")
    out.append("")

    # 3) humor -> none (false negatives)
    humor_to_none = [e for e in errors
                     if e["true"] != "none" and e["pred"] == "none"]
    out.append(f"### Humor Misclassified as None ({len(humor_to_none)} cases)\n")
    for e in humor_to_none:
        out.append(f"- **[{e['speaker']}]** \"{e['line']}\" (true: {e['true']})")
    out.append("")

    # 4) inter-humor confusion
    inter_humor = [e for e in errors
                   if e["true"] != "none" and e["pred"] != "none"
                   and e["true"] != e["pred"]]
    out.append(f"### Inter-Humor Confusion ({len(inter_humor)} cases)\n")
    for e in inter_humor[:15]:
        out.append(f"- **[{e['speaker']}]** \"{e['line']}\"")
        out.append(f"  - True: {e['true']}, Predicted: {e['pred']}")
    if len(inter_humor) > 15:
        out.append(f"\n*... and {len(inter_humor) - 15} more*")
    out.append("")


def main():
    parser = argparse.ArgumentParser(description="Error analysis for humor classification")
    parser.add_argument("error_file", help="Path to error markdown file")
    parser.add_argument("--output", "-o", help="Path to save analysis as markdown")
    args = parser.parse_args()

    errors = parse_errors(args.error_file)
    print(f"Parsed {len(errors)} misclassified examples from {args.error_file}")

    # Build markdown output
    out = []
    out.append("# Error Analysis\n")
    out.append(f"Source: `{args.error_file}`\n")
    out.append(f"Total errors: **{len(errors)}**\n")

    confusion_pair_analysis(errors, out)
    over_under_prediction(errors, out)
    speaker_analysis(errors, out)
    line_length_analysis(errors, out)
    stage_direction_analysis(errors, out)
    qualitative_analysis(errors, out)

    result = "\n".join(out)

    # Always print to console
    print(result)

    # Save to file if --output specified
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
        print(f"\nSaved to {args.output}")


if __name__ == "__main__":
    main()