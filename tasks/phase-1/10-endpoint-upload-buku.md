# 1-10 — Endpoint `POST /books/upload`

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-8, 1-9
**Ukuran review:** kecil (route tipis + test)

## Tujuan
Mengunggah satu PDF lewat Swagger, lalu diproses secara sinkron (boleh untuk lokal dan PDF kecil).

## Lingkup
- Dependensi baru: `python-multipart`.
- `app/routes/books.py` + model Pydantic `BookResponse`.
- Ukuran dibaca secara bertahap dengan batas; berhenti begitu melebihi `MAX_UPLOAD_MB` (tidak membaca seluruh file berukuran besar ke memori).
- Pemetaan error:
  - `file_too_large` → 413
  - `not_pdf` → 415
  - `empty_file`, `invalid_pdf`, `encrypted_pdf`, `no_pages`, `too_many_pages`, `no_extractable_text`, `page_extraction_failed` → 422
  - Database tidak tersedia → 503
- Format error seragam: `{"detail": {"code": "...", "message": "..."}}`.

## Kriteria penerimaan
- [ ] Upload PDF valid → 201 berisi `id`, `status: ready`, `page_count`, `chunk_count`.
- [ ] Upload duplikat → 200 dengan buku yang sudah ada.
- [ ] Setiap kode error memiliki test endpoint.
- [ ] Route handler < 30 baris; logika ada di service.

## Cara review
Coba di `/docs` dengan satu PDF teks dan satu PDF hasil scan.
