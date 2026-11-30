"""Extra — retrieval quality check on data/eval_questions.jsonl (Hit@K and MRR).

Usage: python -m src.evaluate --k 4
"""
import argparse
import json
import os

from src.db import VectorStore
from src.embeddings import EmbeddingsClient

EVAL_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "eval_questions.jsonl")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()

    with open(EVAL_FILE, encoding="utf-8") as f:
        items = [json.loads(line) for line in f if line.strip()]

    embedder, store = EmbeddingsClient(), VectorStore()
    vectors = embedder.embed([it["question"] for it in items])

    hits_at_k, rr_sum = 0, 0.0
    for it, vec in zip(items, vectors):
        found = [h.doc_id for h in store.search(vec, top_k=args.k)]
        rank = found.index(it["expected_doc_id"]) + 1 if it["expected_doc_id"] in found else None
        hits_at_k += rank is not None
        rr_sum += 1 / rank if rank else 0
        mark = f"✅ rank {rank}" if rank else "❌ miss"
        print(f"{mark:12} {it['question'][:70]}")

    n = len(items)
    print(f"\nQuestions: {n} | Hit@{args.k}: {hits_at_k / n:.0%} | MRR: {rr_sum / n:.2f}")


if __name__ == "__main__":
    main()
