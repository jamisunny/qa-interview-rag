"""Step 4 — Embeddings client: turns any text chunk into a searchable vector."""
from __future__ import annotations

from src import config
from src.openai_client import get_client

# Native vector sizes of popular embedding models
_NATIVE_DIMS = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
    "gemini-embedding": 3072,
    "nomic-embed-text": 768,
}
# Models that accept the `dimensions` parameter (can return shorter vectors)
_SUPPORTS_DIMENSIONS = ("text-embedding-3", "gemini-embedding")


def _native_dim(model: str) -> int | None:
    for name, dim in _NATIVE_DIMS.items():
        if model.startswith(name):
            return dim
    return None


class EmbeddingsClient:
    def __init__(self, model: str = config.EMBEDDING_MODEL, dim: int = config.EMBEDDING_DIM, batch_size: int = 32):
        self.client = get_client(config.EMBEDDING_PROVIDER)
        self.model = model
        self.dim = dim
        self.batch_size = batch_size

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one vector per input text (requests are sent in batches)."""
        kwargs = {}
        # text-embedding-3-* and gemini-embedding-* can shorten vectors; ada-002 and nomic cannot
        if self.model.startswith(_SUPPORTS_DIMENSIONS) and self.dim != _native_dim(self.model):
            kwargs["dimensions"] = self.dim

        vectors: list[list[float]] = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]
            response = self.client.embeddings.create(model=self.model, input=batch, **kwargs)
            data = response.data
            # Sort by index when the provider sends it (Gemini may send index=None; then keep the order)
            if all(item.index is not None for item in data):
                data = sorted(data, key=lambda d: d.index)
            vectors.extend(item.embedding for item in data)

        for v in vectors:
            if len(v) != self.dim:
                raise ValueError(f"Expected vector size {self.dim}, got {len(v)}. Check EMBEDDING_DIM in .env")
        return vectors

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]


if __name__ == "__main__":
    # Quick manual check: python -m src.embeddings
    vec = EmbeddingsClient().embed_one("What is boundary value analysis?")
    print(f"Model: {config.EMBEDDING_MODEL}, vector size: {len(vec)}, first values: {vec[:5]}")