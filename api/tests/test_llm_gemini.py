"""GeminiLLM: unit tests mock the network; a real call is opt-in only.

Run the real call with:  RUN_LLM_INTEGRATION_TESTS=1 uv run pytest -m integration tests/test_llm_gemini.py
"""

import os

import httpx
import pytest

from app.services.llm.base import LLMError
from app.services.llm.gemini import GeminiLLM
from app.services.llm.usage import UsageTracker

FAKE_KEY = "fake-secret-api-key-should-never-leak"


def _mock_transport(handler) -> httpx.MockTransport:
    return httpx.MockTransport(handler)


def test_generate_returns_text_and_records_usage(tmp_path, monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}],
                "usageMetadata": {"promptTokenCount": 42, "candidatesTokenCount": 7},
            },
        )

    monkeypatch.setattr(httpx, "post", lambda url, **kw: httpx.Client(transport=_mock_transport(handler)).post(url, **kw))

    tracker = UsageTracker(storage_path=tmp_path / "usage.json", monthly_budget_usd=5.0)
    llm = GeminiLLM(api_key=FAKE_KEY, usage=tracker)

    result = llm.generate("system", "user", {"type": "object"})

    assert result == '{"ok": true}'
    assert tracker.current_month_cost_usd() > 0


def test_http_error_message_never_contains_api_key(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"error": "forbidden"})

    monkeypatch.setattr(httpx, "post", lambda url, **kw: httpx.Client(transport=_mock_transport(handler)).post(url, **kw))

    llm = GeminiLLM(api_key=FAKE_KEY)

    with pytest.raises(LLMError) as exc_info:
        llm.generate("system", "user", {"type": "object"})

    assert FAKE_KEY not in str(exc_info.value)


def test_network_error_message_never_contains_api_key(monkeypatch):
    def raise_timeout(url, **kwargs):
        raise httpx.ConnectTimeout("boom", request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", raise_timeout)

    llm = GeminiLLM(api_key=FAKE_KEY)

    with pytest.raises(LLMError) as exc_info:
        llm.generate("system", "user", {"type": "object"})

    assert FAKE_KEY not in str(exc_info.value)


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv("RUN_LLM_INTEGRATION_TESTS") != "1",
    reason="set RUN_LLM_INTEGRATION_TESTS=1 to call the real Gemini API",
)
def test_real_gemini_call():
    from app.config import Settings

    settings = Settings()
    if settings.gemini_api_key is None:
        pytest.skip("GEMINI_API_KEY not set in api/.env")

    llm = GeminiLLM(api_key=settings.gemini_api_key.get_secret_value())
    schema = {
        "type": "object",
        "properties": {"answer": {"type": "string"}},
        "required": ["answer"],
    }

    result = llm.generate(
        "Balas hanya dengan JSON sesuai schema.",
        "Apa ibu kota Indonesia? Jawab singkat dalam field 'answer'.",
        schema,
    )

    assert "jakarta" in result.lower()
