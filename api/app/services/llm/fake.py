"""In-memory LLMClient implementation for tests. Never touches the network."""

from dataclasses import dataclass, field

from app.services.llm.base import LLMError
from app.services.llm.usage import UsageTracker


@dataclass
class FakeLLM:
    """Returns scripted responses in order; records calls for assertions.

    usage: optional UsageTracker to exercise budget-check/record wiring in
    tests without a real provider.
    """

    responses: list[str] = field(default_factory=list)
    usage: UsageTracker | None = None
    fake_prompt_tokens: int = 10
    fake_completion_tokens: int = 10
    fake_cost_usd: float = 0.0
    calls: list[tuple[str, str, dict]] = field(default_factory=list, init=False)

    def generate(self, system_prompt: str, user_content: str, json_schema: dict) -> str:
        self.calls.append((system_prompt, user_content, json_schema))
        if self.usage is not None:
            self.usage.check_budget()
        if not self.responses:
            raise LLMError("FakeLLM has no scripted responses left")
        response = self.responses.pop(0)
        if self.usage is not None:
            self.usage.record(
                prompt_tokens=self.fake_prompt_tokens,
                completion_tokens=self.fake_completion_tokens,
                cost_usd=self.fake_cost_usd,
            )
        return response
