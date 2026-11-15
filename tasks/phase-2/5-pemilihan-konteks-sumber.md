# 2-5 — Pemilihan konteks sumber untuk soal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** Phase 1 (retriever)
**Ukuran review:** kecil

## Tujuan
Menentukan chunk mana yang diberikan ke LLM sebagai bahan soal.

## Lingkup
- Input: `book_id` + salah satu dari: kueri topik, **atau** rentang halaman.
- Rentang halaman yang pendek (muat dalam batas token) → pakai seluruh chunk di rentang itu.
- Topik → ambil top-k lalu pilih chunk yang **beragam** (hindari chunk yang hampir sama/berurutan), supaya soal mencakup beberapa sub-topik.
- Batas total token konteks dibuat bisa dikonfigurasi.

## Di luar lingkup
Deteksi bab otomatis (dicatat sebagai pengembangan nanti).

## Kriteria penerimaan
- [ ] Test: rentang halaman mengembalikan chunk berurutan; topik mengembalikan chunk yang tidak berulang.
- [ ] Konteks tidak pernah melebihi batas token.
- [ ] Semua chunk berasal dari `book_id` yang diminta.
