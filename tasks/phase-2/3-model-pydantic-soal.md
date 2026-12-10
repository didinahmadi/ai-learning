# 2-3 — Model Pydantic untuk soal pilihan ganda

**Status:** ✅ Selesai — lihat `api/app/schemas/question.py`
**Bergantung pada:** 2-2
**Ukuran review:** sangat kecil

## Tujuan
Satu definisi struktur soal yang dipakai untuk memvalidasi output LLM dan respons API.

## Lingkup
- `GeneratedQuestion`: `question`, `options` (tepat 4, unik, tidak kosong), `correct_option` (0–3), `explanation`, `difficulty`, `source_chunk_ids` (minimal 1).
- Validasi: opsi tidak boleh duplikat (setelah dirapikan), teks tidak boleh kosong.

## Kriteria penerimaan
- [x] Test untuk setiap aturan validasi (opsi ganda, 3/5 opsi, indeks jawaban salah, sumber kosong) —
      `api/tests/test_question_model.py`.
