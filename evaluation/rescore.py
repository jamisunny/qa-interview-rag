"""Re-apply the CURRENT metric rules to answers that were already saved (no new LLM calls).

Used after iteration 1: the list of refusal phrases was extended, so old runs are re-scored
with exactly the same rules as new runs — the comparison stays fair.
Hallucination is not re-scored (it needs the context text, which is not saved).

Usage: python -m evaluation.rescore baseline iter1
"""
import json
import os
import sys

from evaluation import metrics as M
from evaluation.run_eval import DATASET, RESULTS, load_dataset, summarize_answers, to_markdown


def main():
    facts = {it["id"]: it["key_facts"] for it in load_dataset(DATASET)}
    for name in sys.argv[1:]:
        path = os.path.join(RESULTS, f"{name}.json")
        res = json.load(open(path, encoding="utf-8"))
        if "answer_rows" not in res:
            print(f"{name}: no answers saved, skipped")
            continue
        before = res["answers"]["refusal_rate"]["mean"], res["answers"]["answer_correctness"]["mean"]
        for row in res["answer_rows"]:
            if "answer" not in row:
                continue
            if row["type"] == "out_of_scope":
                row["refused"] = M.is_refusal(row["answer"])
            else:
                row["correct"] = M.has_all_facts(row["answer"], facts[row["id"]])
        res["answers"] = summarize_answers(res["answer_rows"], res["repeats"])
        res["rescored"] = True
        json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        open(os.path.join(RESULTS, f"{name}.md"), "w", encoding="utf-8").write(to_markdown(res))
        after = res["answers"]["refusal_rate"]["mean"], res["answers"]["answer_correctness"]["mean"]
        print(f"{name}: refusal rate {before[0]:.1%} -> {after[0]:.1%}, "
              f"answer correctness {before[1]:.1%} -> {after[1]:.1%}")


if __name__ == "__main__":
    main()
