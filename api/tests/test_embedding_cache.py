"""_get_model() loads the model lazily and only once (no per-call reload)."""

import pytest

from app.services import embedding


class FakeModel:
    def get_embedding_dimension(self) -> int:
        return 384


def test_model_loaded_once_and_cached(monkeypatch):
    calls = []

    def fake_constructor(name):
        calls.append(name)
        return FakeModel()

    monkeypatch.setattr(embedding, "SentenceTransformer", fake_constructor)
    embedding._get_model.cache_clear()

    first = embedding._get_model()
    second = embedding._get_model()

    assert first is second
    assert calls == [embedding.EMBEDDING_MODEL]
    embedding._get_model.cache_clear()


def test_wrong_dimension_raises(monkeypatch):
    class WrongDimModel:
        def get_embedding_dimension(self) -> int:
            return 512

    monkeypatch.setattr(embedding, "SentenceTransformer", lambda name: WrongDimModel())
    embedding._get_model.cache_clear()

    try:
        with pytest.raises(embedding.EmbeddingDimensionError):
            embedding._get_model()
    finally:
        embedding._get_model.cache_clear()
