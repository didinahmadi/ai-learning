# 3-8 — Endpoint mengambil kuis untuk siswa (tanpa kunci jawaban)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-7
**Ukuran review:** sangat kecil, tetapi **penting untuk keamanan**

## Tujuan
Siswa tidak bisa melihat jawaban benar dengan membuka DevTools.

## Lingkup
- `GET /quizzes/{id}/take`: hanya untuk kuis `published`.
- Model respons Pydantic **terpisah** yang tidak memiliki field `correct_option` maupun `explanation`.

## Kriteria penerimaan
- [ ] Test memeriksa JSON mentah: tidak ada `correct_option`, `explanation`, atau `source_chunk_ids`.
- [ ] Kuis `draft` → 404.
