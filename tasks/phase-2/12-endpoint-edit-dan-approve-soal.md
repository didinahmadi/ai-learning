# 2-12 — Endpoint edit, approve, dan reject soal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-11
**Ukuran review:** kecil

## Tujuan
Manusia meninjau setiap soal sebelum soal boleh dipakai di ujian.

## Lingkup
- `PATCH /questions/{id}`: ubah teks/opsi/jawaban/penjelasan; divalidasi ulang dengan model Pydantic.
- `POST /questions/{id}/approve` dan `/reject`.
- Transisi status yang diizinkan: draft/needs_review → approved/rejected; soal yang diedit kembali menjadi `draft`.

## Kriteria penerimaan
- [ ] Transisi yang tidak valid → 409.
- [ ] Edit yang membuat soal tidak valid (misalnya 3 opsi) → 422.
