"""Steps 3 & 5 — Vector store on PostgreSQL + pgvector (storage and vector search)."""
from __future__ import annotations

from dataclasses import dataclass

import psycopg

from src import config


def to_pgvector(vec: list[float]) -> str:
    """Convert a Python list into pgvector text format: '[0.1,0.2,...]'."""
    return "[" + ",".join(f"{x:.7f}" for x in vec) + "]"


@dataclass
class SearchHit:
    doc_id: str
    title: str
    section: str
    topic: str
    source: str
    content: str
    score: float  # cosine similarity, 1.0 = identical


class VectorStore:
    def __init__(self, dsn: str = config.DATABASE_URL):
        self.conn = psycopg.connect(dsn, autocommit=True)

    def init_schema(self, dim: int = config.EMBEDDING_DIM, reset: bool = False) -> None:
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            if reset:
                cur.execute("DROP TABLE IF EXISTS chunks;")
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS chunks (
                    id           SERIAL PRIMARY KEY,
                    doc_id       TEXT NOT NULL,
                    chunk_index  INT  NOT NULL,
                    title        TEXT,
                    section      TEXT,
                    topic        TEXT,
                    level        TEXT,
                    tags         TEXT[],
                    source       TEXT,
                    content      TEXT NOT NULL,
                    embedding    vector({dim}) NOT NULL,
                    created_at   TIMESTAMPTZ DEFAULT now(),
                    UNIQUE (doc_id, chunk_index)
                );
                """
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw "
                "ON chunks USING hnsw (embedding vector_cosine_ops);"
            )
            cur.execute("CREATE INDEX IF NOT EXISTS chunks_topic_idx ON chunks (topic);")

    def upsert(self, chunks: list[dict], vectors: list[list[float]]) -> int:
        sql = """
            INSERT INTO chunks (doc_id, chunk_index, title, section, topic, level, tags, source, content, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
            ON CONFLICT (doc_id, chunk_index) DO UPDATE SET
                title = EXCLUDED.title, section = EXCLUDED.section, topic = EXCLUDED.topic,
                level = EXCLUDED.level, tags = EXCLUDED.tags, source = EXCLUDED.source,
                content = EXCLUDED.content, embedding = EXCLUDED.embedding;
        """
        rows = [
            (c["doc_id"], c["chunk_index"], c["title"], c["section"], c["topic"], c["level"],
             c["tags"], c["source"], c["content"], to_pgvector(v))
            for c, v in zip(chunks, vectors)
        ]
        with self.conn.cursor() as cur:
            cur.executemany(sql, rows)
        return len(rows)

    def search(self, query_vector: list[float], top_k: int = config.TOP_K,
               topic: str | None = None, min_score: float = 0.0) -> list[SearchHit]:
        """Return the top_k chunks closest to query_vector (cosine distance `<=>`)."""
        where, params = "", []
        if topic:
            where, params = "WHERE topic = %s", [topic]
        sql = f"""
            SELECT doc_id, title, section, topic, source, content,
                   1 - (embedding <=> %s::vector) AS score
            FROM chunks
            {where}
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
        """
        qv = to_pgvector(query_vector)
        with self.conn.cursor() as cur:
            cur.execute(sql, [qv, *params, qv, top_k])
            hits = [SearchHit(*row) for row in cur.fetchall()]
        return [h for h in hits if h.score >= min_score]

    def topics(self) -> list[str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT topic FROM chunks ORDER BY topic;")
            return [r[0] for r in cur.fetchall()]

    def stats(self) -> tuple[int, int]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*), COUNT(DISTINCT doc_id) FROM chunks;")
            return cur.fetchone()
