"""Simple monthly LLM usage/cost tracker, backed by a local JSON file.

Tracks call count and token usage per calendar month so generate-question
endpoints (future tasks) can refuse new calls once the approved monthly
budget (see docs/decisions/llm-provider.md) is reached. Good enough for a
single-process Phase 2 MVP; not a concurrent-safe ledger.
"""

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from app.services.llm.base import BudgetExceededError


def _current_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


@dataclass
class MonthUsage:
    month: str
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0


@dataclass
class UsageTracker:
    """Tracks spend for one calendar month against a hard monthly budget.

    `storage_path` persists usage across process restarts; pass a path inside
    a test's tmp_path to keep tests isolated from real usage data.
    """

    storage_path: Path
    monthly_budget_usd: float
    _usage: MonthUsage = field(init=False)

    def __post_init__(self) -> None:
        self._usage = self._load()

    def _load(self) -> MonthUsage:
        month = _current_month()
        if self.storage_path.exists():
            data = json.loads(self.storage_path.read_text())
            if data.get("month") == month:
                return MonthUsage(
                    month=month,
                    calls=data.get("calls", 0),
                    prompt_tokens=data.get("prompt_tokens", 0),
                    completion_tokens=data.get("completion_tokens", 0),
                    cost_usd=data.get("cost_usd", 0.0),
                )
        return MonthUsage(month=month)

    def _save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(json.dumps(self._usage.__dict__))

    def current_month_cost_usd(self) -> float:
        self._usage = self._load()
        return self._usage.cost_usd

    def check_budget(self) -> None:
        """Raise BudgetExceededError if this month's spend already hit the cap."""
        if self.current_month_cost_usd() >= self.monthly_budget_usd:
            raise BudgetExceededError(
                f"Monthly LLM budget of ${self.monthly_budget_usd:.2f} reached "
                f"for {self._usage.month}; generation is paused until a manual "
                "approval resets or raises the budget."
            )

    def record(self, *, prompt_tokens: int, completion_tokens: int, cost_usd: float) -> None:
        self._usage = self._load()
        self._usage.calls += 1
        self._usage.prompt_tokens += prompt_tokens
        self._usage.completion_tokens += completion_tokens
        self._usage.cost_usd += cost_usd
        self._save()
