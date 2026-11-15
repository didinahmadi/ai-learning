# 3-5 — Layar 2b: daftar, edit, dan approve soal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-4
**Ukuran review:** sedang

## Lingkup
- Daftar soal per buku dengan filter status dan kesulitan.
- Detail soal: 4 opsi, jawaban benar, penjelasan, **halaman sumber dan kutipan chunk** supaya guru bisa mencocokkan.
- Edit soal, approve, reject. Soal `needs_review` ditandai mencolok.

## Kriteria penerimaan
- [ ] Edit yang tidak valid menampilkan pesan dari server (422).
- [ ] Setelah diedit, status kembali menjadi `draft`.
- [ ] Sumber yang ditampilkan berasal dari `source_chunk_ids` di database.
