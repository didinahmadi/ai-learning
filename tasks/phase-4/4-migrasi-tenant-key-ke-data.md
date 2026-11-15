# 4-4 — Menambahkan `organization_id` ke semua data

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-3
**Ukuran review:** sedang (migrasi berisiko, review dengan teliti)

## Tujuan
Setiap baris data milik tepat satu organisasi.

## Lingkup
- Tambah `organization_id` (NOT NULL, FK) ke `books`, `book_chunks`, `questions`, `quizzes`, `quiz_attempts`.
- Data POC lama dipindahkan ke satu organisasi "default".
- `sha256` unik **per organisasi** (`unique (organization_id, sha256)`), bukan global. Kalau tetap global, organisasi A bisa tahu bahwa organisasi B pernah mengunggah file yang sama.
- Index yang diawali `organization_id` jika diperlukan oleh query.

## Kriteria penerimaan
- [ ] Migrasi diuji pada salinan data (bukan langsung di produksi).
- [ ] Ada langkah rollback yang tertulis.
- [ ] Tidak ada baris dengan `organization_id` kosong setelah migrasi.
