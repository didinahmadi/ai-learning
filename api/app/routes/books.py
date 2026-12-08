"""POST /books/upload, GET /books/{book_id} — Phase 1 book endpoints."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field, field_validator

from app.config import Settings, get_settings
from app.db import DatabaseNotConfiguredError, DatabaseUnavailableError, get_connection
from app.repositories.books import get_book
from app.services.ingestion import BookProcessingError, ingest_pdf
from app.services.pdf_extractor import PdfValidationError
from app.services.retriever import BookNotReadyError, search_book

MAX_TOP_K = 20

router = APIRouter(prefix="/books", tags=["books"])

# Read the upload in fixed-size pieces so an oversized file is rejected
# without ever buffering the whole thing in memory.
_READ_CHUNK_BYTES = 1024 * 1024

_STATUS_BY_ERROR_CODE: dict[str, int] = {
    "file_too_large": 413,
    "not_pdf": 415,
}
_DEFAULT_VALIDATION_STATUS = 422


class BookResponse(BaseModel):
    id: UUID
    title: str
    status: Literal["processing", "ready", "failed"]
    page_count: int | None
    chunk_count: int
    error_message: str | None


class BookDetailResponse(BaseModel):
    id: UUID
    title: str
    filename: str
    status: Literal["processing", "ready", "failed"]
    page_count: int | None
    chunk_count: int
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    top_k: int = Field(default=5, ge=1, le=MAX_TOP_K)

    @field_validator("query")
    @classmethod
    def _query_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("query must not be blank")
        return stripped


class SearchResultItem(BaseModel):
    chunk_id: UUID
    chunk_index: int
    page_number: int
    content: str
    distance: float
    similarity: float


class SearchResponse(BaseModel):
    book_id: UUID
    query: str
    results: list[SearchResultItem]


def _error_detail(code: str, message: str) -> dict:
    return {"code": code, "message": message}


async def _read_upload_within_limit(file: UploadFile, max_bytes: int) -> bytes:
    """Read `file` in chunks, raising before buffering past `max_bytes`."""
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(_READ_CHUNK_BYTES)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                413,
                detail=_error_detail(
                    "file_too_large", f"File exceeds the {max_bytes // (1024 * 1024)} MB upload limit."
                ),
            )
        chunks.append(chunk)
    return b"".join(chunks)


@router.post(
    "/upload",
    response_model=BookResponse,
    responses={
        201: {"description": "PDF indexed"},
        200: {"description": "Identical file already indexed"},
        409: {"description": "An identical file is already being processed"},
        413: {"description": "File too large"},
        415: {"description": "Not a PDF"},
        422: {"description": "PDF rejected (encrypted, scanned, damaged, ...)"},
        503: {"description": "Database unavailable"},
    },
)
async def upload_book(
    file: UploadFile, response: Response, settings: Settings = Depends(get_settings)
) -> BookResponse:
    data = await _read_upload_within_limit(file, settings.max_upload_mb * 1024 * 1024)

    try:
        with get_connection(settings) as conn:
            book, is_duplicate = ingest_pdf(conn, data, file.filename or "untitled.pdf", settings)
    except PdfValidationError as exc:
        status_code = _STATUS_BY_ERROR_CODE.get(exc.code, _DEFAULT_VALIDATION_STATUS)
        raise HTTPException(status_code, detail=_error_detail(exc.code, exc.message)) from exc
    except BookProcessingError as exc:
        raise HTTPException(409, detail=_error_detail("already_processing", str(exc))) from exc
    except (DatabaseNotConfiguredError, DatabaseUnavailableError) as exc:
        raise HTTPException(503, detail=_error_detail("database_unavailable", str(exc))) from exc

    response.status_code = 200 if is_duplicate else 201
    return BookResponse(**book)


@router.get(
    "/{book_id}",
    response_model=BookDetailResponse,
    responses={404: {"description": "Book not found"}, 503: {"description": "Database unavailable"}},
)
def get_book_detail(book_id: UUID, settings: Settings = Depends(get_settings)) -> BookDetailResponse:
    try:
        with get_connection(settings) as conn:
            book = get_book(conn, str(book_id))
    except (DatabaseNotConfiguredError, DatabaseUnavailableError) as exc:
        raise HTTPException(503, detail=_error_detail("database_unavailable", str(exc))) from exc

    if book is None:
        raise HTTPException(404, detail=_error_detail("book_not_found", "No book with this id."))

    return BookDetailResponse(**book)


@router.post(
    "/{book_id}/search",
    response_model=SearchResponse,
    responses={
        404: {"description": "Book not found"},
        409: {"description": "Book is not ready for search"},
        503: {"description": "Database unavailable"},
    },
)
def search_book_chunks(
    book_id: UUID, body: SearchRequest, settings: Settings = Depends(get_settings)
) -> SearchResponse:
    try:
        with get_connection(settings) as conn:
            book = get_book(conn, str(book_id))
            if book is None:
                raise HTTPException(404, detail=_error_detail("book_not_found", "No book with this id."))

            try:
                results = search_book(conn, book, body.query, body.top_k)
            except BookNotReadyError as exc:
                raise HTTPException(409, detail=_error_detail("book_not_ready", str(exc))) from exc
    except (DatabaseNotConfiguredError, DatabaseUnavailableError) as exc:
        raise HTTPException(503, detail=_error_detail("database_unavailable", str(exc))) from exc

    return SearchResponse(
        book_id=book_id,
        query=body.query,
        results=[SearchResultItem(**result.__dict__) for result in results],
    )
