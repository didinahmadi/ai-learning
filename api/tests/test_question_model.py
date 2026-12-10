import pytest
from pydantic import ValidationError

from app.schemas.question import GeneratedQuestion

_CHUNK_ID = "00000000-0000-0000-0000-000000000001"


def _payload(**overrides) -> dict:
    payload = {
        "question": "Apa ibu kota Indonesia?",
        "options": ["Jakarta", "Bandung", "Surabaya", "Medan"],
        "correct_option": 0,
        "explanation": "Jakarta adalah ibu kota Indonesia.",
        "difficulty": "easy",
        "source_chunk_ids": [_CHUNK_ID],
    }
    payload.update(overrides)
    return payload


def test_valid_question_is_accepted():
    question = GeneratedQuestion(**_payload())
    assert question.correct_option == 0
    assert len(question.options) == 4


def test_duplicate_options_rejected():
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(options=["Jakarta", " Jakarta ", "Surabaya", "Medan"]))


@pytest.mark.parametrize(
    "options",
    [
        ["Jakarta", "Bandung", "Surabaya"],
        ["Jakarta", "Bandung", "Surabaya", "Medan", "Semarang"],
    ],
)
def test_option_count_must_be_exactly_four(options):
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(options=options))


@pytest.mark.parametrize("correct_option", [-1, 4])
def test_correct_option_out_of_range_rejected(correct_option):
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(correct_option=correct_option))


def test_empty_source_chunk_ids_rejected():
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(source_chunk_ids=[]))


def test_blank_question_text_rejected():
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(question="   "))


def test_blank_option_rejected():
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(options=["Jakarta", "  ", "Surabaya", "Medan"]))


def test_invalid_difficulty_rejected():
    with pytest.raises(ValidationError):
        GeneratedQuestion(**_payload(difficulty="impossible"))
