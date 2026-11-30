"""Unit tests with a fake model: no download, checks prefixes and output order."""

import numpy as np
import pytest

from app.services import embedding


class FakeModel:
    def __init__(self):
        self.calls: list[str | list[str]] = []

    def get_embedding_dimension(self) -> int:
        return 384

    def encode(self, texts, normalize_embeddings=True):
        self.calls.append(texts)
        if isinstance(texts, str):
            return np.zeros(384)
        return np.array([np.full(384, float(i)) for i in range(len(texts))])


@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    model = FakeModel()
    monkeypatch.setattr(embedding, "_get_model", lambda: model)
    return model


def test_embed_passages_uses_passage_prefix(fake_model):
    embedding.embed_passages(["Halo dunia", "Contoh kedua"])
    assert fake_model.calls[0] == ["passage: Halo dunia", "passage: Contoh kedua"]


def test_embed_query_uses_query_prefix(fake_model):
    embedding.embed_query("Apa itu fotosintesis?")
    assert fake_model.calls[0] == "query: Apa itu fotosintesis?"


def test_embed_passages_preserves_order(fake_model):
    result = embedding.embed_passages(["a", "b", "c"])
    assert len(result) == 3
    assert [vec[0] for vec in result] == [0.0, 1.0, 2.0]


def test_embed_passages_returns_plain_lists(fake_model):
    result = embedding.embed_passages(["a"])
    assert isinstance(result[0], list)
    assert all(isinstance(x, float) for x in result[0])


def test_embed_query_returns_plain_list(fake_model):
    result = embedding.embed_query("a")
    assert isinstance(result, list)
    assert all(isinstance(x, float) for x in result)

