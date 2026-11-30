"""Step 7 (alternative UI) — console chat with the RAG system.

Run: python cli.py            (with RAG)
     python cli.py --no-rag   (plain LLM, for comparison)
"""
import argparse

from src.rag import RAGPipeline


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-rag", action="store_true")
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()

    rag = RAGPipeline()
    print("QA Interview Coach. Type your question (or 'exit').")
    history: list[dict] = []
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit", "quit", "q"}:
            break
        if not q:
            continue
        answer, hits = rag.answer(q, use_rag=not args.no_rag, history=history, top_k=args.k)
        print(f"\nCoach: {answer}")
        if hits:
            print("\nSources:")
            for i, h in enumerate(hits, start=1):
                print(f"  [{i}] {h.title} → {h.section} (score {h.score:.3f})")
        history += [{"role": "user", "content": q}, {"role": "assistant", "content": answer}]


if __name__ == "__main__":
    main()
