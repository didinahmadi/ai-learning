# 2-11 — Endpoint daftar dan detail soal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-2
**Ukuran review:** kecil

## Lingkup
- `GET /books/{book_id}/questions?status=&difficulty=` dengan paginasi sederhana (`limit`/`offset`).
- `GET /questions/{question_id}`.
- Endpoint guru: jawaban benar **boleh** ditampilkan di sini (endpoint kuis siswa ada di Phase 3).

## Kriteria penerimaan
- [ ] Filter status/kesulitan diuji.
- [ ] Soal dari buku lain tidak ikut muncul.
