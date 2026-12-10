"""GeneratedQuestion: validates LLM output before it is persisted or returned by the API."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

OPTION_COUNT = 4


class GeneratedQuestion(BaseModel):
    question: str = Field(min_length=1)
    options: list[str] = Field(min_length=OPTION_COUNT, max_length=OPTION_COUNT)
    correct_option: int = Field(ge=0, le=OPTION_COUNT - 1)
    explanation: str = Field(min_length=1)
    difficulty: Literal["easy", "medium", "hard"]
    source_chunk_ids: list[UUID] = Field(min_length=1)

    @field_validator("question", "explanation")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped

    @field_validator("options")
    @classmethod
    def _options_not_blank_and_unique(cls, value: list[str]) -> list[str]:
        stripped = [option.strip() for option in value]
        if any(not option for option in stripped):
            raise ValueError("options must not be blank")
        if len(set(stripped)) != len(stripped):
            raise ValueError("options must be unique")
        return stripped
