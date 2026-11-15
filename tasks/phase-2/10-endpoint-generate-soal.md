# 2-10 — Endpoint `POST /books/{book_id}/questions/generate`

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-9
**Ukuran review:** kecil

## Lingkup
- Body: `difficulty`, `count`, salah satu dari `topic` atau `page_start`/`page_end`.
- Sinkron untuk POC lokal (beberapa soal saja). Antrean baru ditambahkan jika waktu tunggu terbukti terlalu lama.
- Error: buku tidak ditemukan 404, belum ready 409, anggaran habis 429, LLM gagal 502.

## Kriteria penerimaan
- [ ] Test validasi body dan setiap kode error.
- [ ] Respons berisi soal dengan `status`, `source_pages`, dan `source_chunk_ids`.
