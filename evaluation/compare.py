"""Compare two evaluation runs and check the +30% target.

Usage: python -m evaluation.compare baseline iter1
"""
import json
import os
import sys

RESULTS = os.path.join(os.path.dirname(__file__), "results")


def load(name):
    with open(os.path.join(RESULTS, f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def change(before, after, lower_is_better=False):
    if before == 0:
        return "n/a"
    rel = (after - before) / before * 100
    if lower_is_better:
        rel = -rel
    return f"{rel:+.1f}%"


def main():
    a_name, b_name = sys.argv[1], sys.argv[2]
    a, b = load(a_name), load(b_name)
    ra, rb = a["retrieval"]["overall"], b["retrieval"]["overall"]
    rows = []
    if "context_precision" in ra and "context_precision" in rb:
        rows += [("Context precision (main)", ra["context_precision"], rb["context_precision"], False, True),
                 ("Context recall (must not drop)", ra["context_recall"], rb["context_recall"], False, True),
                 ("Avg chunks sent to LLM", ra["avg_context_chunks"], rb["avg_context_chunks"], True, False)]
    rows += [("Hit@1", a["retrieval"]["overall"]["hit@1"], b["retrieval"]["overall"]["hit@1"], False, True),
            ("MRR@5", a["retrieval"]["overall"]["mrr@5"], b["retrieval"]["overall"]["mrr@5"], False, False),
            ("Hit@5", a["retrieval"]["overall"]["hit@5"], b["retrieval"]["overall"]["hit@5"], False, True)]
    if "answers" in a and "answers" in b:
        for label, key, lower in [("Answer correctness", "answer_correctness", False),
                                  ("Hallucination rate", "hallucination_rate", True),
                                  ("Out-of-scope refusal rate", "refusal_rate", False)]:
            rows.append((label, a["answers"][key]["mean"], b["answers"][key]["mean"], lower, True))
        rows.append(("Latency p50, s", a["answers"]["latency_p50_s"], b["answers"]["latency_p50_s"], True, False))

    print(f"| Metric | {a_name} | {b_name} | Relative change |")
    print("|---|---|---|---|")
    for label, x, y, lower, is_pct in rows:
        fx = f"{x * 100:.1f}%" if is_pct else f"{x:.3f}"
        fy = f"{y * 100:.1f}%" if is_pct else f"{y:.3f}"
        print(f"| {label} | {fx} | {fy} | {change(x, y, lower)} |")

    print("\nHit@1 by query type:")
    print(f"| Type | {a_name} | {b_name} | Relative change |")
    print("|---|---|---|---|")
    for t, blk in a["retrieval"]["by_type"].items():
        y = b["retrieval"]["by_type"].get(t, {}).get("hit@1", 0)
        print(f"| {t} | {blk['hit@1'] * 100:.1f}% | {y * 100:.1f}% | {change(blk['hit@1'], y)} |")

    if "context_precision" in ra and "context_precision" in rb:
        ca, cb = ra["context_precision"], rb["context_precision"]
        goal = ca > 0 and (cb - ca) / ca >= 0.30
        recall_ok = rb["context_recall"] >= ra["context_recall"] - 0.015   # at most one question lost
        print(f"\nTarget (+30% context precision): {'REACHED' if goal else 'NOT reached'}")
        print(f"Control (context recall kept): {'OK' if recall_ok else 'DROPPED'}")


if __name__ == "__main__":
    main()
