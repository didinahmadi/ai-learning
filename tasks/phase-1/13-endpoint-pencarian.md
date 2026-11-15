# 1-13 — Endpoint `POST /books/{book_id}/search`

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-11, 1-12
**Ukuran review:** kecil

## Tujuan
Pencarian semantik lewat Swagger dengan kueri berbahasa Indonesia.

## Lingkup
- Body: `{"query": "...", "top_k": 5}`. `query` 1–500 karakter (tidak boleh hanya spasi); `top_k` 1–20, default 5.
- Buku harus berstatus `ready`; jika tidak → 409 (`book_not_ready`). Tidak ditemukan → 404.
- Respons: `book_id`, `query`, `results[]` berisi `chunk_id`, `chunk_index`, `page_number`, `content`, `distance`, `similarity`.

## Kriteria penerimaan
- [ ] Test validasi: kueri kosong, `top_k` 0/21 → 422.
- [ ] Buku `processing`/`failed` → 409.
- [ ] Setiap hasil menyertakan `chunk_id` dan `page_number` yang berasal dari database (tidak dikarang).
