"""FakeLLM: scripted responses, call recording, no network access."""

import pytest

from app.services.llm.base import LLMError
from app.services.llm.fake import FakeLLM


def test_returns_scripted_responses_in_order():
    llm = FakeLLM(responses=["first", "second"])

    assert llm.generate("sys", "user", {"type": "object"}) == "first"
    assert llm.generate("sys", "user", {"type": "object"}) == "second"


def test_records_calls_for_assertions():
    llm = FakeLLM(responses=["{}"])
    schema = {"type": "object"}

    llm.generate("the system prompt", "the user content", schema)

    assert llm.calls == [("the system prompt", "the user content", schema)]


def test_raises_llm_error_when_no_responses_left():
    llm = FakeLLM(responses=[])

    with pytest.raises(LLMError):
        llm.generate("sys", "user", {})
