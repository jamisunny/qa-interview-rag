"""Automated evaluation of the RAG system (Advanced RAG task, step 2).

Measures 6 metrics on evaluation/datasets/eval_v2.jsonl:
  retrieval:  Hit@1, MRR@5, Hit@3/Hit@5, retrieval latency
  context:    context precision (main after baseline), context recall, chunks sent to the LLM
  answers:    answer correctness (JamiPay key facts), hallucination rate (invented numbers),
              out-of-scope refusal rate, end-to-end latency

Usage:
  python -m evaluation.run_eval --name baseline --retrieval-only      # fast, no LLM
  python -m evaluation.run_eval --name baseline --repeats 2           # full run with answers
  python -m evaluation.run_eval --name iter1 --strategy adaptive      # after an enhancement
  python -m evaluation.run_eval --name sweep --strategy adaptive --retrieval-only --gaps 0.01,0.02,0.03,0.05
  python -m evaluation.run_eval --name scores --score-report         # top-1 similarity: in-scope vs out-of-scope
  python -m evaluation.run_eval --name iter2 --strategy adaptive --gap 0.05 --threshold 0.70
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from collections import defaultdict
from datetime import datetime

from src import config
from src.embeddings import EmbeddingsClient
from src.llm import LLMClient
from src.rag import RAGPipeline, format_context
from src.retrieval import QueryRewriter, Retriever

from evaluation import metrics as M

HERE = os.path.dirname(__file__)
DATASET = os.path.join(HERE, "datasets", "eval_v2.jsonl")
RESULTS = os.path.join(HERE, "results")
CACHE = os.path.join(HERE, ".cache_embeddings.json")
REWRITE_CACHE = os.path.join(HERE, ".cache_rewrites.json")
TYPES = ["exact", "paraphrase", "russian", "keyword", "typo", "out_of_scope"]


class CachedEmbedder:
    """Stores question embeddings in a file: repeated runs are faster, cheaper and identical."""

    def __init__(self, inner: EmbeddingsClient):
        self.inner = inner
        self.cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}

    def _key(self, text):
        return f"{self.inner.model}|{self.inner.dim}|{text}"

    def embed_one(self, text):
        key = self._key(text)
        if key not in self.cache:
            self.cache[key] = self.inner.embed_one(text)
            with open(CACHE, "w", encoding="utf-8") as f:
                json.dump(self.cache, f)
        return self.cache[key]

    def embed(self, texts):
        return [self.embed_one(t) for t in texts]


class CachedRewriter:
    """Stores LLM rewrites of the questions: retrieval metrics stay identical between runs."""

    def __init__(self, inner: QueryRewriter):
        self.inner = inner
        self.cache = json.load(open(REWRITE_CACHE, encoding="utf-8")) if os.path.exists(REWRITE_CACHE) else {}

    def rewrite(self, question):
        key = f"{config.CHAT_PROVIDER}|{config.CHAT_MODEL}|{question}"
        if key not in self.cache:
            self.cache[key] = self.inner.rewrite(question)
            with open(REWRITE_CACHE, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=1)
        return self.cache[key]


def load_dataset(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# ---------------------------------------------------------------------------------------
def run_retrieval(items, retriever, top_k, k=5):
    rows = []
    for it in items:
        if not it["expected"]:
            continue  # out-of-scope questions have no correct chunk
        t0 = time.perf_counter()
        ranked = retriever.rank(it["question"], k)                       # full ranking -> Hit@1, MRR
        latency = time.perf_counter() - t0
        keys = [f"{h.doc_id}::{h.section}" for h in ranked]
        context = retriever.search(it["question"], top_k=top_k, min_score=config.MIN_SCORE)  # what the LLM gets
        ctx_keys = [f"{h.doc_id}::{h.section}" for h in context]
        rows.append({
            "id": it["id"], "type": it["type"], "question": it["question"],
            "search_query": retriever.last_query, "expected": it["expected"],
            "top_keys": keys, "top_scores": [round(h.score, 4) for h in ranked],
            "rank": M.rank_of_expected(keys, it["expected"]), "latency_s": round(latency, 3),
            "context_keys": ctx_keys,
            "context_precision": M.context_precision(ctx_keys, it["expected"]),
            "context_recall": M.context_recall(ctx_keys, it["expected"]),
        })
    return rows


def summarize_retrieval(rows):
    def block(rs):
        ranks = [r["rank"] for r in rs]
        h1 = [1.0 if (r and r == 1) else 0.0 for r in ranks]
        rr = [1 / r if r else 0.0 for r in ranks]
        return {
            "n": len(rs), "hit@1": M.hit_at(ranks, 1), "hit@3": M.hit_at(ranks, 3),
            "hit@5": M.hit_at(ranks, 5), "mrr@5": M.mrr(ranks),
            "hit@1_ci95": M.bootstrap_ci(h1), "mrr@5_ci95": M.bootstrap_ci(rr),
            "context_precision": statistics.fmean(r["context_precision"] for r in rs),
            "context_precision_ci95": M.bootstrap_ci([r["context_precision"] for r in rs]),
            "context_recall": statistics.fmean(r["context_recall"] for r in rs),
            "avg_context_chunks": statistics.fmean(len(r["context_keys"]) for r in rs),
        }
    by_type = defaultdict(list)
    for r in rows:
        by_type[r["type"]].append(r)
    lat = [r["latency_s"] for r in rows]
    return {
        "overall": block(rows),
        "by_type": {t: block(by_type[t]) for t in TYPES if by_type.get(t)},
        "latency_p50_s": M.percentile(lat, 50), "latency_p95_s": M.percentile(lat, 95),
    }


# ---------------------------------------------------------------------------------------
def run_answers(items, pipeline, repeats, top_k):
    subset = [it for it in items if it["key_facts"] or it["type"] == "out_of_scope"]
    rows = []
    for rep in range(1, repeats + 1):
        for n, it in enumerate(subset, 1):
            print(f"  answers: repeat {rep}/{repeats}, question {n}/{len(subset)}", end="\r")
            row = {"id": it["id"], "type": it["type"], "repeat": rep, "question": it["question"]}
            try:
                t0 = time.perf_counter()
                hits = pipeline.retriever.search(it["question"], top_k=top_k, min_score=config.MIN_SCORE)
                answer = pipeline.llm.chat(pipeline.build_messages(it["question"], hits))
                row["latency_s"] = round(time.perf_counter() - t0, 2)
            except Exception as e:  # free APIs can fail (429/503) — record and continue
                row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                rows.append(row)
                continue
            context = format_context(hits)
            row["answer"] = answer
            if it["type"] == "out_of_scope":
                row["refused"] = M.is_refusal(answer)
            else:
                row["correct"] = M.has_all_facts(answer, it["key_facts"])
                row["unsupported_numbers"] = M.unsupported_numbers(answer, context, it["question"])
                row["hallucination"] = bool(row["unsupported_numbers"])
            rows.append(row)
    print()
    return rows


def summarize_answers(rows, repeats):
    ok = [r for r in rows if "error" not in r]

    def per_repeat(field, rs):
        vals = []
        for rep in range(1, repeats + 1):
            xs = [r[field] for r in rs if r["repeat"] == rep and field in r]
            if xs:
                vals.append(sum(xs) / len(xs))
        mean = statistics.fmean(vals) if vals else 0.0
        std = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        return {"mean": mean, "std": std, "per_repeat": vals}

    in_scope = [r for r in ok if r["type"] != "out_of_scope"]
    oos = [r for r in ok if r["type"] == "out_of_scope"]
    lat = [r["latency_s"] for r in ok]
    return {
        "answer_correctness": per_repeat("correct", in_scope),
        "hallucination_rate": per_repeat("hallucination", in_scope),
        "refusal_rate": per_repeat("refused", oos),
        "latency_p50_s": M.percentile(lat, 50), "latency_p95_s": M.percentile(lat, 95),
        "errors": len(rows) - len(ok), "answers": len(ok),
    }


# ---------------------------------------------------------------------------------------
def pct(x):
    return f"{x * 100:.1f}%"


def to_markdown(res):
    r = res["retrieval"]
    o = r["overall"]
    lines = [
        f"### Run `{res['name']}` — strategy `{res['strategy']}` ({res['timestamp']})",
        "",
        f"Embeddings: `{res['embedding_model']}` · LLM: `{res['chat_model']}` · "
        f"in-scope questions: {o['n']}",
        "",
        "**Retrieval**",
        "",
        "| Query type | N | Hit@1 | MRR@5 | Hit@3 | Hit@5 |",
        "|---|---|---|---|---|---|",
    ]
    for t, b in r["by_type"].items():
        lines.append(f"| {t} | {b['n']} | {pct(b['hit@1'])} | {b['mrr@5']:.3f} | {pct(b['hit@3'])} | {pct(b['hit@5'])} |")
    lo, hi = o["hit@1_ci95"]
    mlo, mhi = o["mrr@5_ci95"]
    lines += [
        f"| **all** | **{o['n']}** | **{pct(o['hit@1'])}** | **{o['mrr@5']:.3f}** | **{pct(o['hit@3'])}** | **{pct(o['hit@5'])}** |",
        "",
        f"Hit@1 95% CI: {pct(lo)} – {pct(hi)} · MRR@5 95% CI: {mlo:.3f} – {mhi:.3f} · "
        f"retrieval latency p50 {r['latency_p50_s']:.2f}s, p95 {r['latency_p95_s']:.2f}s",
        "",
        f"**Context sent to the LLM** (top-k {res.get('top_k')}, gap {res.get('gap')}, "
        f"relevance threshold {res.get('threshold')})",
        "",
        "| Query type | Context precision | Context recall | Avg chunks sent |",
        "|---|---|---|---|",
    ]
    for t, b in r["by_type"].items():
        lines.append(f"| {t} | {pct(b['context_precision'])} | {pct(b['context_recall'])} | {b['avg_context_chunks']:.2f} |")
    clo, chi = o["context_precision_ci95"]
    lines += [
        f"| **all** | **{pct(o['context_precision'])}** | **{pct(o['context_recall'])}** | **{o['avg_context_chunks']:.2f}** |",
        "",
        f"Context precision 95% CI: {pct(clo)} – {pct(chi)}",
        "",
    ]
    if "answers" in res:
        a = res["answers"]
        def ms(m):
            return f"{pct(m['mean'])} ± {pct(m['std'])}"
        lines += [
            f"**Answers** ({res['repeats']} repeat(s), {a['answers']} answers, {a['errors']} API errors)",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Answer correctness (JamiPay key facts) | {ms(a['answer_correctness'])} |",
            f"| Hallucination rate (invented numbers) | {ms(a['hallucination_rate'])} |",
            f"| Out-of-scope refusal rate | {ms(a['refusal_rate'])} |",
            f"| End-to-end latency p50 / p95 | {a['latency_p50_s']:.1f}s / {a['latency_p95_s']:.1f}s |",
            "",
        ]
    misses = [x for x in res["retrieval_rows"] if x["rank"] != 1]
    lines += [f"**Retrieval misses at top-1** ({len(misses)})", "",
              "| Type | Question | Search query used | Expected | Got top-1 | Rank of expected |",
              "|---|---|---|---|---|---|"]
    for x in misses:
        got = x["top_keys"][0] if x["top_keys"] else "—"
        used = x.get("search_query") or x["question"]
        used = "(same)" if used == x["question"] else used
        lines.append(f"| {x['type']} | {x['question']} | {used} | {x['expected'][0]} | {got} | {x['rank'] or '>5'} |")
    return "\n".join(lines) + "\n"


def gap_sweep(items, retriever, args, name):
    """Operational condition sweep: how the cut-off gap changes precision vs recall."""
    lines = [f"### Gap sweep for strategy `{retriever.strategy}` (top-k {args.top_k})", "",
             "| Gap | Context precision | Context recall | Avg chunks sent |", "|---|---|---|---|"]
    for g in [float(x) for x in args.gaps.split(",")]:
        retriever.gap = g
        b = summarize_retrieval(run_retrieval(items, retriever, args.top_k))["overall"]
        lines.append(f"| {g} | {pct(b['context_precision'])} | {pct(b['context_recall'])} | {b['avg_context_chunks']:.2f} |")
        print(lines[-1])
    md = "\n".join(lines) + "\n"
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, f"{name}.md"), "w", encoding="utf-8") as f:
        f.write(md)
    if args.append_report:
        with open(os.path.join(HERE, "..", "docs", "report.md"), "a", encoding="utf-8") as f:
            f.write("\n" + md)
    print("\n" + md + f"Saved: evaluation/results/{name}.md")


def score_report(items, retriever, name):
    """Top-1 similarity of questions that ARE in the knowledge base vs questions that are NOT.
    A good relevance threshold lies between the two groups."""
    ins, oos = [], []
    for it in items:
        top = retriever.rank(it["question"], 1)
        score = top[0].score if top else 0.0
        (oos if it["type"] == "out_of_scope" else ins).append((score, it["question"]))
    ins.sort()
    oos.sort(reverse=True)
    lines = [f"### Top-1 similarity: in-scope vs out-of-scope ({name})", "",
             "| Group | N | Min | Median | Max |", "|---|---|---|---|---|"]
    for label, xs in [("in-scope", ins), ("out-of-scope", oos)]:
        v = [x[0] for x in xs]
        lines.append(f"| {label} | {len(v)} | {min(v):.3f} | {statistics.median(v):.3f} | {max(v):.3f} |")
    lines += ["", "**Lowest in-scope questions**", "", "| Score | Question |", "|---|---|"]
    lines += [f"| {sc:.3f} | {q} |" for sc, q in ins[:5]]
    lines += ["", "**Out-of-scope questions**", "", "| Score | Question |", "|---|---|"]
    lines += [f"| {sc:.3f} | {q} |" for sc, q in oos]
    gap_lo, gap_hi = max(x[0] for x in oos), min(x[0] for x in ins)
    lines += ["", (f"The groups are separated: any threshold between {gap_lo:.3f} and {gap_hi:.3f} "
                   f"keeps all in-scope questions and blocks all out-of-scope ones. "
                   f"Middle value: {(gap_lo + gap_hi) / 2:.3f}")
              if gap_lo < gap_hi else
              (f"The groups overlap ({gap_hi:.3f} – {gap_lo:.3f}): a threshold cannot separate them perfectly.")]
    md = "\n".join(lines) + "\n"
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, f"{name}.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(md + f"\nSaved: evaluation/results/{name}.md")


def main():
    ap = argparse.ArgumentParser(description="Evaluate the RAG system")
    ap.add_argument("--name", help="run name, e.g. baseline or iter1 (default: strategy name)")
    ap.add_argument("--strategy", default=config.RETRIEVAL_STRATEGY)
    ap.add_argument("--dataset", default=DATASET)
    ap.add_argument("--retrieval-only", action="store_true", help="skip LLM answers (fast)")
    ap.add_argument("--repeats", type=int, default=2, help="repeats of the answer phase (noise estimate)")
    ap.add_argument("--top-k", type=int, default=config.TOP_K, help="chunks given to the LLM")
    ap.add_argument("--no-cache", action="store_true", help="do not cache question embeddings")
    ap.add_argument("--gap", type=float, default=config.CONTEXT_GAP, help="adaptive strategy: score gap")
    ap.add_argument("--threshold", type=float, default=config.RELEVANCE_THRESHOLD,
                    help="adaptive strategy: relevance gate (0 = off)")
    ap.add_argument("--score-report", action="store_true",
                    help="show top-1 similarity of in-scope vs out-of-scope questions (to choose --threshold)")
    ap.add_argument("--gaps", help="retrieval-only sweep of several gaps, e.g. 0.01,0.02,0.03,0.05")
    ap.add_argument("--append-report", action="store_true", help="append the summary to docs/report.md")
    args = ap.parse_args()
    name = args.name or args.strategy

    items = load_dataset(args.dataset)
    base_embedder = EmbeddingsClient()
    embedder = base_embedder if args.no_cache else CachedEmbedder(base_embedder)
    rewriter = None
    if args.strategy == "rewrite":
        rewriter = QueryRewriter() if args.no_cache else CachedRewriter(QueryRewriter())
    retriever = Retriever(strategy=args.strategy, embedder=embedder, rewriter=rewriter, gap=args.gap,
                          threshold=args.threshold)

    if args.score_report:
        return score_report(items, retriever, name)
    if args.gaps:
        return gap_sweep(items, retriever, args, name)

    print(f"Retrieval: {sum(1 for i in items if i['expected'])} questions, strategy '{args.strategy}'...")
    rrows = run_retrieval(items, retriever, args.top_k)
    res = {
        "name": name, "strategy": args.strategy, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "embedding_model": config.EMBEDDING_MODEL, "chat_model": config.CHAT_MODEL,
        "chat_provider": config.CHAT_PROVIDER, "dataset": os.path.basename(args.dataset),
        "top_k": args.top_k, "gap": args.gap if args.strategy == "adaptive" else None,
        "threshold": args.threshold if args.strategy == "adaptive" else None,
        "retrieval": summarize_retrieval(rrows), "retrieval_rows": rrows,
    }

    if not args.retrieval_only:
        # Real latency: answers use a fresh (non-cached) embedder
        pipeline = RAGPipeline()
        pipeline.retriever = Retriever(strategy=args.strategy, embedder=base_embedder,
                                       store=retriever.store, gap=args.gap, threshold=args.threshold)
        print(f"Answers with '{config.CHAT_MODEL}' ({config.CHAT_PROVIDER}), {args.repeats} repeat(s)...")
        arows = run_answers(items, pipeline, args.repeats, args.top_k)
        res["repeats"] = args.repeats
        res["answers"] = summarize_answers(arows, args.repeats)
        res["answer_rows"] = arows

    os.makedirs(RESULTS, exist_ok=True)
    old_path = os.path.join(RESULTS, f"{name}.json")
    if args.retrieval_only and os.path.exists(old_path):
        # re-running only retrieval must not delete the (slow) answer results of the same run
        old = json.load(open(old_path, encoding="utf-8"))
        for key in ("answers", "answer_rows", "repeats"):
            if key in old and old.get("strategy") == args.strategy:
                res[key] = old[key]
    with open(os.path.join(RESULTS, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    md = to_markdown(res)
    with open(os.path.join(RESULTS, f"{name}.md"), "w", encoding="utf-8") as f:
        f.write(md)
    if args.append_report:
        with open(os.path.join(HERE, "..", "docs", "report.md"), "a", encoding="utf-8") as f:
            f.write("\n" + md)
    print("\n" + md)
    print(f"Saved: evaluation/results/{name}.json and .md")


if __name__ == "__main__":
    main()
