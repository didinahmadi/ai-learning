"""UsageTracker: records spend and enforces the monthly budget hard stop."""

from pathlib import Path

import pytest

from app.services.llm.base import BudgetExceededError
from app.services.llm.fake import FakeLLM
from app.services.llm.usage import UsageTracker


def _tracker(tmp_path: Path, budget: float = 5.0) -> UsageTracker:
    return UsageTracker(storage_path=tmp_path / "usage.json", monthly_budget_usd=budget)


def test_record_accumulates_cost_and_persists(tmp_path: Path):
    tracker = _tracker(tmp_path)

    tracker.record(prompt_tokens=100, completion_tokens=50, cost_usd=1.0)
    tracker.record(prompt_tokens=100, completion_tokens=50, cost_usd=1.5)

    assert tracker.current_month_cost_usd() == 2.5

    # A fresh tracker pointed at the same file sees the persisted total.
    reloaded = _tracker(tmp_path)
    assert reloaded.current_month_cost_usd() == 2.5


def test_check_budget_passes_under_cap(tmp_path: Path):
    tracker = _tracker(tmp_path, budget=5.0)
    tracker.record(prompt_tokens=1, completion_tokens=1, cost_usd=4.0)

    tracker.check_budget()  # must not raise


def test_check_budget_raises_once_cap_reached(tmp_path: Path):
    tracker = _tracker(tmp_path, budget=5.0)
    tracker.record(prompt_tokens=1, completion_tokens=1, cost_usd=5.0)

    with pytest.raises(BudgetExceededError):
        tracker.check_budget()


def test_fake_llm_refuses_calls_once_budget_exceeded(tmp_path: Path):
    tracker = _tracker(tmp_path, budget=5.0)
    tracker.record(prompt_tokens=1, completion_tokens=1, cost_usd=5.0)
    llm = FakeLLM(responses=["should never be returned"], usage=tracker)

    with pytest.raises(BudgetExceededError):
        llm.generate("sys", "user", {})

    # The call was refused before consuming a scripted response.
    assert llm.calls == [("sys", "user", {})]
    assert llm.responses == ["should never be returned"]
