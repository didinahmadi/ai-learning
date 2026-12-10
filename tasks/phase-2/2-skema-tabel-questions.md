# 2-2 — Skema tabel `questions`

**Status:** ✅ Selesai — lihat `sql/002_questions.sql`
**Bergantung pada:** 2-1
**Ukuran review:** kecil (1 file SQL)

## Tujuan
Menyimpan soal pilihan ganda beserta jejak sumbernya.

## Lingkup
`sql/002_questions.sql`:
- `questions`: `id`, `book_id` FK, `question_text`, `options` (jsonb, tepat 4), `correct_option` (0–3), `explanation`, `difficulty` ∈ {easy, medium, hard}, `status` ∈ {draft, needs_review, approved, rejected}, `source_chunk_ids` (uuid[]), `source_pages` (int[]), `generator_model`, `created_at`, `updated_at`.
- RLS aktif tanpa policy (sama seperti Phase 1).

## Keputusan yang perlu disetujui reviewer
`source_chunk_ids` sebagai array (sederhana) vs tabel `question_sources` (lebih ketat, ada FK). Usulan: **array dulu**, pindah ke tabel jika butuh query balik dari chunk ke soal.

## Kriteria penerimaan
- [x] Constraint menolak `difficulty`/`status` yang tidak valid dan `correct_option` di luar 0–3.
- [x] Script aman dijalankan ulang; test integrasi opt-in (`api/tests/test_questions_schema.py`,
      `RUN_SUPABASE_TESTS=1 uv run pytest -m integration tests/test_questions_schema.py`).
