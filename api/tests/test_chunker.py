"""Chunker tests use a fake word-count tokenizer, not the real E5 model."""

from app.services.chunker import chunk_pages
from app.services.pdf_extractor import PageText
import sys

def count_words(text: str) -> int:
    """Fake, cheap stand-in for embedding.count_tokens: counts whitespace-split words."""
    return len(text.split())


def test_short_page_becomes_one_chunk():
    pages = [PageText(page_number=1, text="Fotosintesis adalah proses tumbuhan membuat energi.")]

    chunks = chunk_pages(pages, max_tokens=50, overlap_tokens=5, count_tokens=count_words)
    breakpoint()  # Debugging breakpoint
    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].page_number == 1
    assert chunks[0].content == "Fotosintesis adalah proses tumbuhan membuat energi."


def test_empty_page_produces_no_chunk():
    pages = [
        PageText(page_number=1, text="Halaman dengan isi."),
        PageText(page_number=2, text=""),
        PageText(page_number=3, text="Halaman lain dengan isi."),
    ]

    chunks = chunk_pages(pages, max_tokens=50, overlap_tokens=5, count_tokens=count_words)

    assert [c.page_number for c in chunks] == [1, 3]


def test_long_page_splits_into_multiple_chunks_with_overlap():
    # 12 "sentences" of 4 words each = 48 words, forces a split at max_tokens=20.
    sentences = [f"Kalimat nomor {i} selesai." for i in range(1, 13)]
    page = PageText(page_number=1, text=" ".join(sentences))

    chunks = chunk_pages([page], max_tokens=20, overlap_tokens=5, count_tokens=count_words)

    assert len(chunks) > 1
    for chunk in chunks:
        assert count_words(chunk.content) <= 20
        assert chunk.page_number == 1

    # chunk_index is sequential and deterministic.
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))

    # consecutive chunks on the same page share overlapping tail/head text.
    first_tail_words = chunks[0].content.split()[-3:]
    second_head_words = chunks[1].content.split()[: len(first_tail_words)]
    assert set(first_tail_words) & set(second_head_words)


def test_chunks_do_not_cross_page_boundaries():
    pages = [
        PageText(page_number=1, text="Isi halaman satu yang agak panjang di sini untuk diuji."),
        PageText(page_number=2, text="Isi halaman dua yang juga agak panjang untuk pengujian."),
    ]

    chunks = chunk_pages(pages, max_tokens=6, overlap_tokens=2, count_tokens=count_words)

    page_numbers_seen = {c.page_number for c in chunks}
    assert page_numbers_seen == {1, 2}
    # No chunk's content mixes words that only exist on the other page.
    page1_chunks = [c for c in chunks if c.page_number == 1]
    page2_chunks = [c for c in chunks if c.page_number == 2]
    assert all("dua" not in c.content for c in page1_chunks)
    assert all("satu" not in c.content for c in page2_chunks)


def test_chunk_index_is_deterministic_across_runs():
    pages = [PageText(page_number=1, text="Satu dua tiga empat lima enam tujuh delapan.")]

    first = chunk_pages(pages, max_tokens=4, overlap_tokens=1, count_tokens=count_words)
    second = chunk_pages(pages, max_tokens=4, overlap_tokens=1, count_tokens=count_words)

    assert [(c.chunk_index, c.page_number, c.content) for c in first] == [
        (c.chunk_index, c.page_number, c.content) for c in second
    ]


def test_single_long_sentence_is_split_safely_without_error():
    # One "sentence" (no punctuation) far longer than max_tokens.
    long_sentence = " ".join(f"kata{i}" for i in range(1, 31))  # 30 words
    page = PageText(page_number=1, text=long_sentence)

    chunks = chunk_pages([page], max_tokens=10, overlap_tokens=2, count_tokens=count_words)

    assert len(chunks) > 1
    for chunk in chunks:
        assert count_words(chunk.content) <= 10


def test_paragraph_boundaries_are_preferred_split_points():
    page = PageText(
        page_number=1,
        text="Paragraf pertama berisi lima kata.\n\nParagraf kedua juga lima kata.",
    )

    chunks = chunk_pages([page], max_tokens=5, overlap_tokens=0, count_tokens=count_words)

    assert len(chunks) == 2
    assert chunks[0].content == "Paragraf pertama berisi lima kata."
    assert chunks[1].content == "Paragraf kedua juga lima kata."
