"""Google Gemini adapter (primary provider, see docs/decisions/llm-provider.md).

Uses the plain REST generateContent endpoint with responseSchema for
structured JSON output, so no extra Gemini SDK dependency is needed.
"""

from dataclasses import dataclass

import httpx

from app.services.llm.base import LLMError
from app.services.llm.usage import UsageTracker

_API_BASE = "https://generativelanguage.googleapis.com/v1beta"

# Pricing per docs/decisions/llm-provider.md (checked 2026-12-08); re-verify
# against the official pricing page before relying on this for real spend.
_INPUT_USD_PER_1M_TOKENS = 0.30
_OUTPUT_USD_PER_1M_TOKENS = 2.50


@dataclass
class GeminiLLM:
    api_key: str
    model: str = "gemini-flash-lite-latest"
    timeout_seconds: float = 30.0
    max_output_tokens: int = 2048
    usage: UsageTracker | None = None

    def generate(self, system_prompt: str, user_content: str, json_schema: dict) -> str:
        if self.usage is not None:
            self.usage.check_budget()

        url = f"{_API_BASE}/models/{self.model}:generateContent"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_content}]}],
            "generationConfig": {
                "maxOutputTokens": self.max_output_tokens,
                "responseMimeType": "application/json",
                "responseSchema": json_schema,
            },
        }

        try:
            response = httpx.post(
                url,
                params={"key": self.api_key},
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPStatusError as exc:
            raise LLMError(f"Gemini request failed with status {exc.response.status_code}") from None
        except httpx.HTTPError:
            raise LLMError("Gemini request failed (network error or timeout)") from None

        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            raise LLMError("Gemini response had no usable content") from None

        if self.usage is not None:
            usage_meta = data.get("usageMetadata", {})
            prompt_tokens = usage_meta.get("promptTokenCount", 0)
            completion_tokens = usage_meta.get("candidatesTokenCount", 0)
            cost_usd = (
                prompt_tokens * _INPUT_USD_PER_1M_TOKENS / 1_000_000
                + completion_tokens * _OUTPUT_USD_PER_1M_TOKENS / 1_000_000
            )
            self.usage.record(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost_usd=cost_usd,
            )

        return text
