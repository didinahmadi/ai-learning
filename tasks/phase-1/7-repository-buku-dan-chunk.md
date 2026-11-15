# 1-7 — Fungsi database untuk buku dan chunk

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-3
**Ukuran review:** sedang (±120 baris SQL/Python + test integrasi)

## Tujuan
Semua query SQL untuk `books` dan `book_chunks` berada di satu modul, dengan query berparameter. Route dan service tidak menulis SQL sendiri.

## Lingkup
`app/repositories/books.py` (atau di dalam `db.py` jika masih kecil):
- `get_book_by_sha256(conn, sha256)`
- `get_book(conn, book_id)`
- `create_book(conn, title, filename, sha256) -> book` (status `processing`)
- `replace_chunks(conn, book_id, chunks_with_embeddings)`: hapus chunk lama lalu insert yang baru dalam **satu transaksi**.
- `mark_ready(conn, book_id, page_count, chunk_count)` / `mark_failed(conn, book_id, safe_message)`
- Vektor dikirim sebagai literal teks `'[...]'::vector`, tanpa dependensi tambahan.

## Di luar lingkup
Fungsi pencarian (task 1-11).

## Kriteria penerimaan
- [ ] Semua query memakai parameter (`%s`), tidak ada string formatting SQL.
- [ ] `replace_chunks` yang dijalankan dua kali tidak menggandakan chunk.
- [ ] Test integrasi opt-in; data test dibersihkan atau di-rollback.

## Cara review
Baca setiap fungsi, cek bahwa semua query berparameter dan setiap query `book_chunks` memakai filter `book_id`.
