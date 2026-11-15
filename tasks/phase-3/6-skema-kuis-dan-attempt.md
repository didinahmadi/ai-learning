# 3-6 — Skema kuis dan percobaan (attempt)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** Phase 2 (tabel `questions`)
**Ukuran review:** kecil (1 file SQL)

## Lingkup
`sql/003_quizzes.sql`:
- `quizzes`: `id`, `title`, `status` (draft/published), `created_at`.
- `quiz_questions`: `quiz_id`, `question_id`, `position`; unique `(quiz_id, question_id)`.
- `quiz_attempts`: `id`, `quiz_id`, `participant_name` (sementara, karena belum ada login), `score`, `total`, `submitted_at`.
- `attempt_answers`: `attempt_id`, `question_id`, `selected_option`, `is_correct`.
- RLS aktif tanpa policy.

## Keputusan yang perlu disetujui reviewer
Kuis menyimpan **referensi** ke soal. Jika soal diedit setelah kuis dipublikasikan, hasil lama bisa berubah arti. Usulan: soal yang sudah dipakai di kuis `published` dikunci (tidak bisa diedit).

## Kriteria penerimaan
- [ ] Hanya soal `approved` yang bisa dimasukkan ke kuis (dicek di service + test).
- [ ] Script aman dijalankan ulang; test integrasi opt-in.
