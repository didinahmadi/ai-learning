# 1-15 — Evaluasi relevansi manual (≥10 kueri Indonesia)

**Status:** ✅ Selesai — lihat `docs/eval/phase-1-relevansi.md`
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
- [x] ≥10 kueri ditinjau oleh manusia. (12 kueri)
- [x] Ringkasan: berapa kueri yang menemukan halaman benar di top-3/top-5. (10/12 top-1 tepat; 12/12 top-3 relevan atau sesuai ekspektasi untuk kueri "tidak ada di buku")
- [x] Jika hasilnya buruk: catat dugaan penyebab (ukuran chunk, ekstraksi) sebelum menyetel ulang. (hasil cukup baik; dugaan penyebab noise minor dicatat di dokumen)
