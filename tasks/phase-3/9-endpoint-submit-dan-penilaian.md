# 3-9 — Endpoint submit jawaban dan penilaian di server

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-8
**Ukuran review:** kecil

## Lingkup
- `POST /quizzes/{id}/attempts`: body `participant_name` + `answers: [{question_id, selected_option}]`.
- Skor dihitung **di server** dari database; nilai dari klien tidak pernah dipercaya.
- Respons: skor, total, dan per soal apakah benar, jawaban benar, serta penjelasan (ditampilkan setelah submit).

## Kriteria penerimaan
- [ ] `question_id` yang bukan bagian kuis → 422.
- [ ] Jawaban ganda untuk soal yang sama → 422.
- [ ] Soal yang tidak dijawab dihitung salah.
