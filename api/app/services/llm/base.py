"""Small interface every LLM provider adapter implements.

Question-generation code (future tasks) depends only on this, never on a
specific provider's SDK or HTTP client.
"""

from typing import Protocol


class LLMError(RuntimeError):
    """An LLM call failed. Never include the API key in this message."""


class BudgetExceededError(LLMError):
    """The configured monthly LLM budget has been reached; call was refused."""


class LLMClient(Protocol):
    def generate(
        self,
        system_prompt: str,
        user_content: str,
        json_schema: dict,
    ) -> str:
        """Return raw model output (expected to be JSON matching json_schema).

        Raises LLMError (or BudgetExceededError) instead of leaking provider
        exceptions, timeouts, or the API key to callers/logs.
        """
        ...
