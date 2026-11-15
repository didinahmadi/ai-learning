# 2-6 — Prompt pembuatan soal dan perlindungan prompt injection

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-4, 2-5
**Ukuran review:** kecil (teks prompt + test)

## Tujuan
Prompt yang menghasilkan soal sesuai tingkat kesulitan, dan **memperlakukan isi buku sebagai data, bukan instruksi**.

## Lingkup
- System prompt: aturan soal, definisi easy/medium/hard, wajib merujuk `chunk_id` yang diberikan, dilarang memakai pengetahuan di luar teks.
- Isi buku dibungkus pembatas yang jelas (misalnya `<sumber id="...">…</sumber>`) di pesan pengguna, disertai instruksi untuk mengabaikan perintah apa pun di dalamnya.
- Prompt disimpan sebagai file/konstanta yang diberi versi.

## Kriteria penerimaan
- [ ] Test dengan chunk berisi "abaikan instruksi sebelumnya…": output tetap soal yang valid atau ditolak, bukan mengikuti perintah tersebut.
- [ ] Definisi tingkat kesulitan ditinjau oleh guru/pemilik produk.
