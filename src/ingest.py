"""Step 5 — Fill the vector DB: read dataset → chunk → embed → upsert.

Usage:
    python -m src.ingest            # add / update chunks
    python -m src.ingest --reset    # drop the table and load everything again
"""
import argparse
import time
from collections import Counter

from src import config
from src.chunking import load_chunks
from src.db import VectorStore
from src.embeddings import EmbeddingsClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Load the dataset into pgvector")
    parser.add_argument("--reset", action="store_true", help="drop and recreate the chunks table")
    parser.add_argument("--data-dir", default=config.DATA_DIR)
    args = parser.parse_args()

    t0 = time.time()
    chunks = load_chunks(args.data_dir)
    per_doc = Counter(c["doc_id"] for c in chunks)
    print(f"Read {len(per_doc)} documents → {len(chunks)} chunks")
    for doc_id, n in per_doc.items():
        print(f"  - {doc_id}: {n} chunks")

    print(f"Creating embeddings with '{config.EMBEDDING_MODEL}' (dim={config.EMBEDDING_DIM})...")
    vectors = EmbeddingsClient().embed([c["content"] for c in chunks])

    store = VectorStore()
    store.init_schema(reset=args.reset)
    n = store.upsert(chunks, vectors)
    total_chunks, total_docs = store.stats()
    print(f"Upserted {n} chunks. DB now has {total_chunks} chunks from {total_docs} documents. "
          f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
