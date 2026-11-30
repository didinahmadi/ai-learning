"""Local multilingual E5 embeddings. The only place passage:/query: prefixes exist."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
EMBEDDING_DIM = 384  # locked to the book_chunks.embedding vector(384) column


class EmbeddingDimensionError(RuntimeError):
    """The loaded model's output dimension doesn't match EMBEDDING_DIM."""


@lru_cache
def _get_model() -> SentenceTransformer:
    """Load EMBEDDING_MODEL once and cache it; raises if its output isn't 384-d."""
    model = SentenceTransformer(EMBEDDING_MODEL)
    actual_dim = model.get_embedding_dimension()
    if actual_dim != EMBEDDING_DIM:
        raise EmbeddingDimensionError(
            f"{EMBEDDING_MODEL} produced {actual_dim}-d vectors, expected {EMBEDDING_DIM}"
        )
    return model


def embed_passages(texts: list[str]) -> list[list[float]]:
    """Embed document chunks for indexing. Adds the `passage: ` prefix E5 expects."""
    model = _get_model()
    prefixed = [f"passage: {text}" for text in texts]
    vectors = model.encode(prefixed, normalize_embeddings=True)
    return [vector.tolist() for vector in vectors]


def embed_query(text: str) -> list[float]:
    """Embed a search query. Adds the `query: ` prefix E5 expects."""
    model = _get_model()
    vector = model.encode(f"query: {text}", normalize_embeddings=True)
    return vector.tolist()


def count_tokens(text: str) -> int:
    """Token count under the same tokenizer the model encodes with."""
    model = _get_model()
    return len(model.tokenizer.encode(text, add_special_tokens=False))
