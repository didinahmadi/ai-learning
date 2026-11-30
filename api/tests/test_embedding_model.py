"""Opt-in tests with the real E5 model. Run with: RUN_MODEL_TESTS=1 uv run pytest"""

import math
import os

import pytest

from app.services.embedding import EMBEDDING_DIM, embed_passages, embed_query

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_MODEL_TESTS") != "1",
    reason="set RUN_MODEL_TESTS=1 to run with the real E5 model",
)


def _norm(vector: list[float]) -> float:
    return math.sqrt(sum(x * x for x in vector))


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def test_embedding_dimension_and_normalization():
    vectors = embed_passages(["Fotosintesis mengubah cahaya menjadi energi."])
    assert len(vectors[0]) == EMBEDDING_DIM
    assert math.isclose(_norm(vectors[0]), 1.0, abs_tol=1e-3)


def test_similar_sentences_score_higher_than_unrelated():
    query = embed_query("Bagaimana tumbuhan membuat energi?")
    related = embed_passages(
        ["Fotosintesis adalah proses tumbuhan mengubah cahaya menjadi energi kimia."]
    )[0]
    unrelated = embed_passages(
        ["Harga minyak dunia naik akibat konflik geopolitik."]
    )[0]

    assert _dot(query, related) > _dot(query, unrelated)
