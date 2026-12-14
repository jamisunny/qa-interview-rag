"""Retrieval strategies. The strategy is chosen with RETRIEVAL_STRATEGY in .env.

  vector  — baseline: embed the question as it is and take the nearest chunks (Module 3 version)
  adaptive — iteration 1: smart cut-off. Take the top chunks as usual, but send to the LLM only
            the chunks whose similarity is close to the best one (score >= best - CONTEXT_GAP).
            Usually 1-2 chunks instead of always 4: less noise, shorter prompt, faster answer.
            Iteration 2 adds a relevance gate: if even the best chunk scores below
            RELEVANCE_THRESHOLD, no context is sent and the assistant says it has no information.
  rewrite — (tested idea, not used: baseline Hit@1 was already 92.6%) the LLM first rewrites the question into a clear English search query
            (translates Russian, fixes typos, uses QA terms), then we search with BOTH the original
            and the rewritten query and keep the best score for every chunk

New strategies are added here, so the baseline always stays available and can be measured again
with the same evaluation script.
"""
from __future__ import annotations

from src import config
from src.db import SearchHit, VectorStore
from src.embeddings import EmbeddingsClient

STRATEGIES = ("vector", "adaptive", "rewrite")

REWRITE_PROMPT = """You rewrite user questions into search queries for a knowledge base about \
software testing (QA) and the internal QA rules of the company JamiPay.
The knowledge base is written in English.

Rules:
- Translate the question into English if it is in another language.
- Fix spelling mistakes.
- Use standard QA terminology (for example: "boundary value analysis", "flaky tests",
  "severity", "Definition of Done", "status code", "test card").
- Keep company names such as JamiPay.
- If the question is very short, turn it into a full question.
- Answer with ONE line: only the rewritten query, no explanations, no quotes."""


class QueryRewriter:
    """Turns a user question into a clean English search query with the chat LLM."""

    def __init__(self, llm=None):
        if llm is None:
            from src.llm import LLMClient
            llm = LLMClient(temperature=0.0)  # deterministic as far as the model allows
        self.llm = llm

    def rewrite(self, question: str) -> str:
        text = self.llm.chat([
            {"role": "system", "content": REWRITE_PROMPT},
            {"role": "user", "content": question},
        ])
        line = (text or "").strip().splitlines()[0].strip().strip('"').strip("'") if text else ""
        return line or question  # fall back to the original question


class Retriever:
    def __init__(self, strategy: str = config.RETRIEVAL_STRATEGY, embedder=None, store=None, rewriter=None,
                 gap: float = config.CONTEXT_GAP, threshold: float = config.RELEVANCE_THRESHOLD):
        if strategy not in STRATEGIES:
            raise ValueError(f"Unknown RETRIEVAL_STRATEGY '{strategy}'. Available: {', '.join(STRATEGIES)}")
        self.strategy = strategy
        self.gap = gap
        self.threshold = threshold
        self.embedder = embedder or EmbeddingsClient()
        self.store = store or VectorStore()
        self.rewriter = rewriter if rewriter is not None else (QueryRewriter() if strategy == "rewrite" else None)
        self.last_query = None  # the query actually used for search (shown in evaluation reports)

    def rank(self, query: str, k: int = 5) -> list[SearchHit]:
        """Full ranking of the best k chunks, without any cut-off (used for Hit@1 / MRR)."""
        if self.strategy == "rewrite":
            return self._rewrite(query, k, None, 0.0)
        self.last_query = query
        return self._vector(query, k, None, 0.0)

    def search(self, query: str, top_k: int = config.TOP_K, topic: str | None = None,
               min_score: float = 0.0) -> list[SearchHit]:
        """The chunks that will be sent to the LLM as context."""
        if self.strategy == "adaptive":
            self.last_query = query
            return self._adaptive(query, top_k, topic, min_score)
        if self.strategy == "vector":
            self.last_query = query
            return self._vector(query, top_k, topic, min_score)
        if self.strategy == "rewrite":
            return self._rewrite(query, top_k, topic, min_score)
        raise ValueError(self.strategy)

    # --- strategies -------------------------------------------------------------
    def _vector(self, query, top_k, topic, min_score):
        vector = self.embedder.embed_one(query)
        return self.store.search(vector, top_k, topic, min_score)

    def _adaptive(self, query, top_k, topic, min_score):
        hits = self._vector(query, top_k, topic, min_score)
        if not hits:
            return hits
        best = hits[0].score
        # iteration 2 — relevance gate: nothing is similar enough -> no context at all
        if best < self.threshold:
            return []
        # keep the best chunk and only those that are almost as similar as the best one
        return [h for h in hits if h.score >= best - self.gap]

    def _rewrite(self, query, top_k, topic, min_score):
        rewritten = self.rewriter.rewrite(query)
        self.last_query = rewritten
        # Search with the original AND the rewritten query: the original protects questions
        # that were already good, the rewritten one fixes language, typos and wording.
        best: dict[tuple[str, str], SearchHit] = {}
        for q in dict.fromkeys([query, rewritten]):   # unique, keeps order
            for hit in self._vector(q, top_k * 2, topic, 0.0):
                key = (hit.doc_id, hit.section)
                if key not in best or hit.score > best[key].score:
                    best[key] = hit
        hits = sorted(best.values(), key=lambda h: h.score, reverse=True)
        return [h for h in hits if h.score >= min_score][:top_k]
