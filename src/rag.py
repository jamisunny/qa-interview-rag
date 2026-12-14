"""Step 8 — RAG pipeline: user input → embedding → vector search → LLM with context."""
from __future__ import annotations

from typing import Iterator

from src import config
from src.db import SearchHit
from src.retrieval import Retriever
from src.llm import LLMClient

SYSTEM_PROMPT_RAG = """You are "QA Interview Coach" — an assistant that helps junior QA engineers \
prepare for interviews and follow the internal QA processes of the company JamiPay.

Rules:
1. Answer using the CONTEXT documents below. Cite them inline as [1], [2] etc.
2. If the context does not contain the answer, start your reply with exactly: \
"The knowledge base has no information about this." Then you may add a short general answer marked "(general knowledge)".
3. Never invent JamiPay rules, policies, numbers or names. If a JamiPay rule is not written in the context, \
do NOT describe it and do NOT say that the handbook contains it.
4. Be concise and practical; give examples when useful.
5. Answer in the same language as the user's question."""

SYSTEM_PROMPT_PLAIN = "You are a helpful assistant for junior QA engineers. Answer in the language of the question."


def format_context(hits: list[SearchHit]) -> str:
    blocks = []
    for i, h in enumerate(hits, start=1):
        blocks.append(f"[{i}] {h.title} / {h.section} (topic: {h.topic}; source: {h.source})\n{h.content}")
    return "\n\n---\n\n".join(blocks)


class RAGPipeline:
    def __init__(self):
        self.retriever = Retriever()
        self.store = self.retriever.store
        self.llm = LLMClient()

    def retrieve(self, query: str, top_k: int = config.TOP_K, topic: str | None = None,
                 min_score: float = config.MIN_SCORE) -> list[SearchHit]:
        # 1) user input → embedding, 2) vector search (strategy is set by RETRIEVAL_STRATEGY)
        return self.retriever.search(query, top_k, topic, min_score)

    def build_messages(self, query: str, hits: list[SearchHit], history: list[dict] | None = None,
                       use_rag: bool = True) -> list[dict]:
        """3) Put the original question and the found documents into ONE context window."""
        if not use_rag:
            return [{"role": "system", "content": SYSTEM_PROMPT_PLAIN}, *(history or [])[-6:],
                    {"role": "user", "content": query}]
        context = format_context(hits) if hits else "(no relevant documents found)"
        user_content = f"CONTEXT:\n{context}\n\nQUESTION:\n{query}"
        return [{"role": "system", "content": SYSTEM_PROMPT_RAG}, *(history or [])[-6:],
                {"role": "user", "content": user_content}]

    def answer(self, query: str, use_rag: bool = True, history: list[dict] | None = None,
               **retrieve_kwargs) -> tuple[str, list[SearchHit]]:
        hits = self.retrieve(query, **retrieve_kwargs) if use_rag else []
        return self.llm.chat(self.build_messages(query, hits, history, use_rag)), hits

    def answer_stream(self, query: str, use_rag: bool = True, history: list[dict] | None = None,
                      **retrieve_kwargs) -> tuple[Iterator[str], list[SearchHit]]:
        hits = self.retrieve(query, **retrieve_kwargs) if use_rag else []
        return self.llm.stream(self.build_messages(query, hits, history, use_rag)), hits
