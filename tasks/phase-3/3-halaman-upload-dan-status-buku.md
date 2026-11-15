# 3-3 — Layar 1: upload buku dan status indexing

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-2
**Ukuran review:** kecil

## Lingkup
- Endpoint baru `GET /books` (daftar buku: judul, status, jumlah halaman/chunk) jika belum ada.
- Form upload PDF dengan validasi ukuran di sisi klien (server tetap yang menentukan).
- Daftar buku dengan status `processing` / `ready` / `failed` dan pesan error yang aman.
- Kotak pencarian sederhana per buku (memakai endpoint search Phase 1) untuk mengecek isi.

## Kriteria penerimaan
- [ ] Upload PDF teks → muncul di daftar dengan status `ready`.
- [ ] Upload PDF hasil scan → pesan error yang jelas.
- [ ] Tombol upload dinonaktifkan selama proses berjalan.
