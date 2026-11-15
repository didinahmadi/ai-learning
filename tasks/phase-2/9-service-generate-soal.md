# 2-9 — Service pembuatan soal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-5 s.d. 2-8
**Ukuran review:** sedang

## Tujuan
Menggabungkan pemilihan konteks → prompt → LLM → validasi → cek sumber → simpan sebagai draft.

## Lingkup
- `app/services/question_generator.py`: `generate_questions(book_id, difficulty, count, topic|pages)`.
- `count` dibatasi (misalnya maks. 10 per permintaan).
- Simpan `generator_model` dan versi prompt di setiap soal.
- Laporan hasil: berapa soal diminta, berhasil, dan ditolak.

## Kriteria penerimaan
- [ ] Test end-to-end dengan `FakeLLM` + database opt-in.
- [ ] Buku yang belum `ready` → ditolak.
- [ ] Soal yang ditolak validasi tidak tersimpan.
