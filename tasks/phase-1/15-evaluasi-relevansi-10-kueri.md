# 1-15 — Evaluasi relevansi manual (≥10 kueri Indonesia)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-13
**Ukuran review:** dokumen (dinilai manusia)

## Tujuan
Membuktikan bahwa pencarian benar-benar menemukan bagian yang relevan, sesuai syarat lanjut ke Phase 2.

## Lingkup
- Pilih satu buku teks 10–20 halaman yang boleh dipakai (milik sendiri atau domain publik). **PDF tidak di-commit.**
- Tulis ≥10 kueri berbahasa Indonesia dengan variasi:
  - kueri yang memakai kata persis di buku
  - parafrase/sinonim
  - pertanyaan konsep
  - kueri yang jawabannya tidak ada di buku (seharusnya skornya rendah)
- Sebelum menjalankan, catat halaman yang **seharusnya** ditemukan untuk setiap kueri.
- Simpan hasilnya di `docs/eval/phase-1-relevansi.md`.

## Format tabel
| # | Kueri | Halaman yang diharapkan | Top-3 halaman ditemukan | Relevan? (ya/sebagian/tidak) | Catatan |
|---|---|---|---|---|---|

## Kriteria penerimaan
- [ ] ≥10 kueri ditinjau oleh manusia.
- [ ] Ringkasan: berapa kueri yang menemukan halaman benar di top-3/top-5.
- [ ] Jika hasilnya buruk: catat dugaan penyebab (ukuran chunk, ekstraksi) sebelum menyetel ulang.
