"""Split per-page text into overlapping chunks, without crossing page boundaries."""

import re
from collections.abc import Callable
from dataclasses import dataclass

from app.services.pdf_extractor import PageText

DEFAULT_MAX_TOKENS = 450
DEFAULT_OVERLAP_TOKENS = 50

_PARAGRAPH_SPLIT = re.compile(r"\n{2,}")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_WORD_SPLIT = re.compile(r"\s+")

TokenCounter = Callable[[str], int]


@dataclass(frozen=True)
class Chunk:
    chunk_index: int  # 0, 1, 2, ... sequential within the book
    page_number: int  # 1-based, matches the source PDF page
    content: str


def _split_long_unit(unit: str, max_tokens: int, count_tokens: TokenCounter) -> list[str]:
    """Break a single unit (sentence/word) that alone exceeds max_tokens, word by word."""
    words = _WORD_SPLIT.split(unit)
    pieces: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word]) if current else word
        if current and count_tokens(candidate) > max_tokens:
            pieces.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        pieces.append(" ".join(current))
    return pieces


def _units_for_page(text: str, max_tokens: int, count_tokens: TokenCounter) -> list[str]:
    """Break page text into paragraph/sentence-sized units, splitting oversized ones."""
    units: list[str] = []
    for paragraph in _PARAGRAPH_SPLIT.split(text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if count_tokens(paragraph) <= max_tokens:
            units.append(paragraph)
            continue
        for sentence in _SENTENCE_SPLIT.split(paragraph):
            sentence = sentence.strip()
            if not sentence:
                continue
            if count_tokens(sentence) <= max_tokens:
                units.append(sentence)
            else:
                units.extend(_split_long_unit(sentence, max_tokens, count_tokens))
    return units


def _take_overlap_suffix(text: str, overlap_tokens: int, count_tokens: TokenCounter) -> str:
    """Return the longest word-aligned suffix of `text` that fits within overlap_tokens."""
    if overlap_tokens <= 0:
        return ""
    words = _WORD_SPLIT.split(text)
    suffix_words: list[str] = []
    for word in reversed(words):
        candidate = [word, *suffix_words]
        if count_tokens(" ".join(candidate)) > overlap_tokens:
            break
        suffix_words = candidate
    return " ".join(suffix_words)


def _chunk_page(
    page: PageText,
    max_tokens: int,
    overlap_tokens: int,
    count_tokens: TokenCounter,
) -> list[str]:
    """Pack a single page's units into chunk strings, with overlap carried between them."""
    units = _units_for_page(page.text, max_tokens, count_tokens)
    if not units:
        return []

    chunks: list[str] = []
    current = ""
    for unit in units:
        candidate = f"{current} {unit}".strip() if current else unit
        if current and count_tokens(candidate) > max_tokens:
            chunks.append(current)
            overlap = _take_overlap_suffix(current, overlap_tokens, count_tokens)
            carried = f"{overlap} {unit}".strip() if overlap else unit
            current = carried if count_tokens(carried) <= max_tokens else unit
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def chunk_pages(
    pages: list[PageText],
    max_tokens: int,
    overlap_tokens: int,
    count_tokens: TokenCounter,
) -> list[Chunk]:
    """Chunk each page's text independently, keeping sequential chunk_index per book.

    Empty pages produce no chunks. Chunks never span page boundaries, so
    page_number on each chunk is unambiguous.
    """
    chunks: list[Chunk] = []
    for page in pages:
        if not page.text.strip():
            continue
        for content in _chunk_page(page, max_tokens, overlap_tokens, count_tokens):
            chunks.append(Chunk(chunk_index=len(chunks), page_number=page.page_number, content=content))
    return chunks
