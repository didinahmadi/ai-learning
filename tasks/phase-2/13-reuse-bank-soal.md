# 2-13 — Penggunaan ulang bank soal (hindari generate berulang)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-9
**Ukuran review:** kecil

## Tujuan
Menghemat biaya: jangan membuat soal baru jika soal yang cocok sudah ada.

## Lingkup
- Sebelum generate: hitung soal approved/draft yang sudah ada untuk buku + kesulitan + sumber yang sama; tawarkan soal itu dulu.
- Deteksi soal hampir sama (kemiripan embedding teks soal) saat menyimpan → tandai sebagai duplikat.

## Kriteria penerimaan
- [ ] Permintaan kedua dengan parameter sama tidak memanggil LLM jika jumlah soal sudah cukup.
- [ ] Soal yang hampir sama tidak tersimpan dua kali.
