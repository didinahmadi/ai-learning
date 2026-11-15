# 2-8 — Cek dukungan sumber dan penandaan untuk review

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-7
**Ukuran review:** kecil

## Tujuan
Menandai soal yang jawaban/penjelasannya mungkin tidak didukung teks sumber.

## Lingkup
- Pengecekan murah tanpa LLM tambahan: kemiripan embedding antara (jawaban benar + penjelasan) dan chunk sumber, dengan ambang batas yang bisa dikonfigurasi.
- Di bawah ambang → status `needs_review`, di atas → `draft`.
- **Tidak ada soal yang otomatis `approved`.**

## Keputusan yang perlu disetujui reviewer
Pengecekan kedua dengan LLM ("apakah jawaban ini didukung teks?") lebih akurat tetapi menggandakan biaya. Usulan: tunda sampai evaluasi 2-14 menunjukkan perlu.

## Kriteria penerimaan
- [ ] Test: penjelasan yang tidak berhubungan dengan sumber → `needs_review`.
- [ ] Ambang batas didokumentasikan sebagai heuristik, bukan jaminan kebenaran.
