"""Validate a digital PDF and extract its text page by page (no OCR in Phase 1)."""

import logging
import re
import unicodedata
from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError

logger = logging.getLogger(__name__)

PDF_SIGNATURE = b"%PDF-"
# The PDF spec tolerates junk before the header; readers accept it within 1 KB.
SIGNATURE_SEARCH_BYTES = 1024
# Below this many letters/digits across the whole document we treat the PDF as
# image-only/scanned rather than indexing near-empty chunks.
MIN_TEXT_CHARS = 50

_LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"})
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_HORIZONTAL_SPACE = re.compile(r"[ \t  -​ 　]+")
_HYPHEN_LINEBREAK = re.compile(r"(\w)-\n(\w)")
_BLANK_LINES = re.compile(r"\n{3,}")


class PdfValidationError(ValueError):
    """Rejected PDF. `code` is machine-readable; `message` is safe to show users."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class PageText:
    page_number: int  # 1-based, matches the PDF page order
    text: str  # normalized; may be "" for pages with no extractable text


@dataclass(frozen=True)
class ExtractedPdf:
    page_count: int
    pages: list[PageText]  # one entry per PDF page, in order

    @property
    def empty_pages(self) -> list[int]:
        return [p.page_number for p in self.pages if not p.text]


def normalize_text(text: str) -> str:
    """Tidy whitespace without changing words or line structure.

    - NFC (not NFKC): NFKC would turn "x²" into "x2" and alter meaning.
    - Ligatures expanded so "ﬁsika" matches the query "fisika".
    - Line-break hyphens are kept ("ber-\\nlari" -> "ber-lari"), not removed:
      Indonesian reduplication ("anak-\\nanak") would otherwise become "anakanak".
    - Single newlines are kept (headings, list items); 3+ newlines collapse to 2.
    """
    text = unicodedata.normalize("NFC", text).translate(_LIGATURES)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_CHARS.sub("", text)
    text = _HORIZONTAL_SPACE.sub(" ", text)
    text = "\n".join(line.strip() for line in text.split("\n"))
    text = _HYPHEN_LINEBREAK.sub(r"\1-\2", text)
    text = _BLANK_LINES.sub("\n\n", text)
    return text.strip()


def _count_text_chars(pages: list[PageText]) -> int:
    return sum(ch.isalnum() for p in pages for ch in p.text)


def extract_pdf(
    data: bytes,
    *,
    max_bytes: int,
    max_pages: int,
    min_text_chars: int = MIN_TEXT_CHARS,
) -> ExtractedPdf:
    """Validate `data` as a selectable-text PDF and return per-page text.

    Raises PdfValidationError for anything that should not be indexed.
    """
    if not data:
        raise PdfValidationError("empty_file", "The uploaded file is empty.")
    if len(data) > max_bytes:
        raise PdfValidationError(
            "file_too_large",
            f"File exceeds the {max_bytes // (1024 * 1024)} MB upload limit.",
        )
    if PDF_SIGNATURE not in data[:SIGNATURE_SEARCH_BYTES]:
        raise PdfValidationError("not_pdf", "The file is not a PDF.")

    try:
        reader = PdfReader(BytesIO(data))
        encrypted = reader.is_encrypted
        page_count = 0 if encrypted else len(reader.pages)
    except (PdfReadError, ValueError, KeyError, TypeError) as exc:
        logger.info("PDF parse failed: %s", type(exc).__name__)
        raise PdfValidationError("invalid_pdf", "The PDF is damaged or unreadable.") from exc

    if encrypted:
        raise PdfValidationError(
            "encrypted_pdf", "Encrypted or password-protected PDFs are not supported."
        )
    if page_count == 0:
        raise PdfValidationError("no_pages", "The PDF has no pages.")
    if page_count > max_pages:
        raise PdfValidationError(
            "too_many_pages",
            f"The PDF has {page_count} pages; the limit is {max_pages}.",
        )

    pages: list[PageText] = []
    for index, page in enumerate(reader.pages):
        page_number = index + 1
        try:
            raw = page.extract_text() or ""
        except Exception as exc:  # pypdf can raise many types on malformed content
            logger.info("Text extraction failed on page %d: %s", page_number, type(exc).__name__)
            raise PdfValidationError(
                "page_extraction_failed",
                f"Could not extract text from page {page_number}.",
            ) from exc
        pages.append(PageText(page_number=page_number, text=normalize_text(raw)))

    if _count_text_chars(pages) < min_text_chars:
        raise PdfValidationError(
            "no_extractable_text",
            "No selectable text found. Scanned or image-only PDFs are not supported yet.",
        )

    return ExtractedPdf(page_count=page_count, pages=pages)
