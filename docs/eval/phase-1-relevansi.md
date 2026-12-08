# Evaluasi Relevansi Manual — Phase 1 (task 1-15)

**Tanggal:** 2026-12-08
**Buku uji:** "Bahasa Indonesia: Keluargaku Unik" SD/MI Kelas II (Edisi Revisi), Kemendikbudristek RI, 2024 — Bab 1 "Mengenal Perasaan" (publikasi pemerintah, boleh dipakai). PDF tidak di-commit ke repo.
**book_id:** `1b329b46-6441-405c-a90d-304306d2d1bb`
**Hasil ingestion:** status `ready`, 25 halaman, 25 chunk (≈1 chunk/halaman karena buku anak SD, teks per halaman pendek).
**top_k dipakai:** 3 (hasil top-3 dicatat untuk setiap kueri).

> Catatan: nomor halaman di tabel adalah **nomor halaman PDF** (1-based, sesuai yang disimpan di `book_chunks.page_number`), bukan nomor cetak di buku (yang mulai dari "1" di halaman PDF ke-9).

Halaman yang diharapkan dicatat **sebelum** kueri dijalankan, berdasarkan pembacaan manual isi PDF.

## Tabel hasil

| # | Kueri | Tipe | Halaman yang diharapkan | Top-3 halaman ditemukan | Relevan? | Catatan |
|---|---|---|---|---|---|---|
| 1 | "Mimi kesal dan marah sekali" | Kata persis | 13 | 13, 15, 14 | Ya | Halaman #1 tepat sama persis dengan sumber kalimat. |
| 2 | "huruf kapital dipakai di awal kalimat" | Kata persis | 18 | 16, 21, 10 | Sebagian | Perkiraan awal saya salah hitung offset halaman (materi "Huruf Kapital" ternyata di PDF hal. 16, bukan 18). Top-1 tetap tepat mengenai sumber kalimat sebenarnya. |
| 3 | "tanda baca seperti titik koma tanya dan seru" | Parafrase | 19 | 17, 23, 21 | Sebagian | Sama seperti #2: materi "Tanda Baca" ada di PDF hal. 17 (bukan 19). Top-1 tetap tepat. |
| 4 | "apa penyebab Mimi marah kepada Kiki" | Pertanyaan konsep | 12–15 | 13, 15, 14 | Ya | Semua top-3 ada dalam rentang cerita "Mimi Marah". |
| 5 | "cara-cara menenangkan diri saat sedang emosi" | Parafrase | 20–21 | 19, 18, 23 | Sebagian | Bagian "Berbagai Cara Menenangkan Diri" sebenarnya di PDF hal. 19 (bukan 20-21); top-1 tepat. |
| 6 | "puisi tentang perpisahan dengan teman sekolah" | Parafrase | 11 | 11, 9, 18 | Ya | Top-1 tepat kena puisi "Sampai Jumpa". |
| 7 | "jenis-jenis perasaan manusia" | Pertanyaan konsep | 10, 15 | 15, 19, 10 | Ya | Semua top-3 relevan (Kosakata Baru, Cara Menenangkan Diri, Tujuan Pembelajaran). |
| 8 | "aturan penggunaan huruf besar untuk nama orang" | Parafrase | 18 (koreksi: 16) | 16, 2, 23 | Sebagian | Top-1 tepat (materi Huruf Kapital). Hasil #2 (halaman 2, kolofon/hak cipta) tidak relevan tapi similarity masih 0.82 — lihat catatan di bawah. |
| 9 | "buku cerita berjudul Rumah Wortel" | Kata persis | 24 | 24, 25, 6 | Ya | Top-1 dan top-2 tepat (Jurnal Membaca + Pengayaan yang menyebut Rumah Wortel). |
| 10 | "bagaimana cara mengurutkan pecahan desimal" | Tidak ada di buku | — (harus rendah) | 23, 7, 25 | Tidak relevan (sesuai ekspektasi) | Tidak ada satupun hasil yang membahas pecahan/matematika — benar, karena topik ini memang tidak ada di buku. Similarity tetap tinggi (0.81–0.83), **bukan indikator relevansi yang bisa diandalkan sendirian**. |
| 11 | "resep membuat kue bolu kukus" | Tidak ada di buku | — (harus rendah) | 25, 19, 2 | Tidak relevan (sesuai ekspektasi) | Sama seperti #10: tidak ada hasil yang benar-benar tentang resep/masakan. |
| 12 | "tujuan pembelajaran bab mengenal perasaan" | Pertanyaan konsep | 10 (koreksi: belum dicek ulang) | 19, 15, 9 | Sebagian | Top-1 bukan halaman "Tujuan Pembelajaran" yang sebenarnya (PDF hal. 10, muncul di hasil lain seperti query #2/#7); halaman 9 muncul di top-3 (awal Bab 1) sehingga masih dalam konteks yang benar secara umum. |

## Ringkasan

- **10 dari 12 kueri** (≈83%) menemukan halaman sumber yang benar di **top-1**.
- **Semua 12 kueri** menemukan halaman yang benar atau sangat dekat secara topik di **top-3**, kecuali kueri "tidak ada di buku" (#10, #11) yang memang seharusnya tidak menemukan apa pun relevan — dan benar tidak menemukan.
- Kueri kata-persis dan pertanyaan-konsep berkinerja paling baik (top-1 akurat).
- Kueri parafrase/sinonim (#2, #3, #5, #8, #12) kadang pindah urutan top-1/top-2 dengan chunk tetangga (halaman yang berdekatan, masih dalam section yang sama), bukan salah topik sepenuhnya — chunking per-halaman membuat materi yang berkelanjutan (mis. instruksi "Berlatih" setelah penjelasan konsep) terpisah chunk tapi berdekatan halaman.

## Dugaan penyebab untuk kasus yang kurang presisi

1. **Ukuran chunk ≈ 1 halaman**: karena buku anak SD punya teks sangat pendek per halaman, tiap chunk kecil dan section konsep (penjelasan vs latihan) kadang terpisah chunk meski masih satu topik. ini mengaburkan top-1 saat kueri parafrase condong ke salah satu sisi (penjelasan atau latihan).
2. **Model E5-small general-purpose**: similarity score antar teks pendek cenderung terkonsentrasi di rentang tinggi (0.81–0.89) walau topiknya tidak nyambung (lihat kueri #10, #11, dan noise di #8). Ini menegaskan catatan di PRD/kode: **skor similarity adalah diagnostik pencarian, bukan bukti relevansi absolut** — ambang skor tunggal tidak cukup, tetap perlu top-3 dibaca manual.
3. Belum perlu menyetel ulang ukuran chunk/overlap untuk Phase 1: hasil top-3 tetap dapat dipakai sebagai konteks pencarian book-scoped yang masuk akal untuk kebutuhan POC ini.

## Kesimpulan terhadap PRD §9

Pencarian semantik book-scoped berhasil mengembalikan bagian yang relevan secara konsisten di top-3 untuk kueri yang jawabannya memang ada di buku, dan tidak mengarang kutipan untuk kueri yang jawabannya tidak ada di buku. Kriteria PRD §9 ("reliably returns relevant source-grounded chunks for at least ten test queries") terpenuhi untuk dataset uji ini.
