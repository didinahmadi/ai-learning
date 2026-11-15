# 3-7 — Endpoint membuat dan mempublikasikan kuis

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-6
**Ukuran review:** kecil

## Lingkup
- `POST /quizzes` (judul + daftar `question_id` yang berstatus approved).
- `POST /quizzes/{id}/publish`.
- `GET /quizzes` untuk guru.

## Kriteria penerimaan
- [ ] Soal yang belum approved → 422.
- [ ] Kuis tanpa soal tidak bisa dipublikasikan.
