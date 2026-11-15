import pytest

from app.services.pdf_extractor import PdfValidationError, extract_pdf, normalize_text
from tests.pdf_factory import make_pdf

MB = 1024 * 1024
LIMITS = {"max_bytes": 20 * MB, "max_pages": 30}

PAGE_1 = "Bab 1 Fotosintesis\nTumbuhan hijau mengubah cahaya matahari menjadi energi kimia."
PAGE_3 = "Bab 2 Respirasi\nSel menggunakan oksigen untuk memecah glukosa menjadi energi."


def _expect_error(data: bytes, code: str, **limits) -> PdfValidationError:
    with pytest.raises(PdfValidationError) as info:
        extract_pdf(data, **{**LIMITS, **limits})
    assert info.value.code == code
    return info.value


# --- happy path & page provenance -------------------------------------------


def test_extracts_text_with_1_based_page_numbers():
    result = extract_pdf(make_pdf([PAGE_1, None, PAGE_3]), **LIMITS)

    assert result.page_count == 3
    assert [p.page_number for p in result.pages] == [1, 2, 3]
    assert "Fotosintesis" in result.pages[0].text
    assert result.pages[1].text == ""
    assert "Respirasi" in result.pages[2].text
    assert "Respirasi" not in result.pages[0].text
    assert result.empty_pages == [2]


def test_preserves_line_structure():
    result = extract_pdf(make_pdf([PAGE_1]), **LIMITS)
    assert result.pages[0].text.split("\n")[0] == "Bab 1 Fotosintesis"


# --- rejections ---------------------------------------------------------------


def test_rejects_empty_file():
    _expect_error(b"", "empty_file")


def test_rejects_oversized_file():
    error = _expect_error(make_pdf([PAGE_1]), "file_too_large", max_bytes=100)
    assert "MB" in error.message


def test_rejects_non_pdf_signature():
    _expect_error(b"PK\x03\x04 this is a zip file" * 10, "not_pdf")


def test_rejects_damaged_pdf():
    _expect_error(b"%PDF-1.7\n" + b"\x00garbage" * 50, "invalid_pdf")


def test_rejects_too_many_pages():
    error = _expect_error(make_pdf([PAGE_1] * 4), "too_many_pages", max_pages=3)
    assert "4 pages" in error.message


def test_rejects_encrypted_pdf():
    _expect_error(make_pdf([PAGE_1], password="rahasia"), "encrypted_pdf")


def test_rejects_encrypted_pdf_even_with_empty_password():
    _expect_error(make_pdf([PAGE_1], password=""), "encrypted_pdf")


def test_rejects_image_only_pdf():
    error = _expect_error(make_pdf([None, None, None]), "no_extractable_text")
    assert "Scanned" in error.message


def test_rejects_nearly_empty_text():
    _expect_error(make_pdf(["12", "Hal 3"]), "no_extractable_text")


# --- normalization ------------------------------------------------------------


def test_normalize_collapses_spaces_and_strips_lines():
    assert normalize_text("  Energi \t  kinetik  \r\nadalah  ") == "Energi kinetik\nadalah"


def test_normalize_collapses_blank_line_runs_but_keeps_paragraphs():
    assert normalize_text("Paragraf satu.\n\n\n\n\nParagraf dua.") == "Paragraf satu.\n\nParagraf dua."


def test_normalize_keeps_hyphen_for_indonesian_reduplication():
    assert normalize_text("anak-\nanak bermain") == "anak-anak bermain"


def test_normalize_expands_ligatures_and_removes_control_chars():
    assert normalize_text("ﬁsika\x00 dasar\x07") == "fisika dasar"


def test_normalize_does_not_change_superscripts():
    assert normalize_text("E = mc²") == "E = mc²"
