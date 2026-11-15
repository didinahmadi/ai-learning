# 1-11 — Endpoint `GET /books/{book_id}`

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-7
**Ukuran review:** sangat kecil

## Tujuan
Melihat status dan metadata sebuah buku.

## Lingkup
- Respons: `id`, `title`, `filename`, `status`, `page_count`, `chunk_count`, `error_message`, `created_at`, `updated_at`.
- `book_id` divalidasi sebagai UUID oleh FastAPI (422 jika formatnya salah).
- Buku tidak ditemukan → 404.

## Di luar lingkup
Daftar semua buku dan hapus buku. Tambahkan nanti jika memang dibutuhkan.

## Kriteria penerimaan
- [ ] Test: ditemukan (200), tidak ditemukan (404), UUID tidak valid (422).
- [ ] `error_message` hanya berisi pesan aman.
