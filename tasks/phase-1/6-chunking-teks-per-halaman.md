# 1-6 — Chunking teks per halaman

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-4, 1-5 (tokenizer)
**Ukuran review:** sedang (±120 baris kode + test)

## Tujuan
Memecah teks setiap halaman menjadi potongan (chunk) yang sedikit tumpang tindih, tanpa kehilangan nomor halaman asalnya.

## Lingkup
- `app/services/chunker.py`: `chunk_pages(pages, max_tokens, overlap_tokens) -> list[Chunk]`.
- `Chunk`: `chunk_index` (0, 1, 2, … berurutan per buku), `page_number`, `content`.
- Panjang dihitung dengan tokenizer E5 yang dioper sebagai fungsi, supaya test unit bisa memakai tokenizer palsu yang ringan.
- Utamakan memotong di batas paragraf/kalimat, baru di batas token bila terpaksa.

## Di luar lingkup
Deteksi bab/judul, chunk yang melintasi beberapa halaman.

## Keputusan yang perlu disetujui reviewer
1. **Chunk tidak melintasi halaman.** Kolom `page_number` hanya menyimpan satu halaman, jadi chunk yang mencakup halaman 4–5 tidak bisa dicatat dengan jujur.
2. **Ukuran chunk ±450 token, overlap ±50 token (±11%).** PRD menyarankan 500–800 token, tetapi `multilingual-e5-small` hanya membaca **512 token** (termasuk prefix `passage: `). Token di atas batas itu **dipotong diam-diam** dan tidak ikut di-embed. Angka ini dibuat bisa dikonfigurasi.
3. Halaman kosong dilewati (tidak menghasilkan chunk).

## Kriteria penerimaan
- [ ] Setiap chunk ≤ `max_tokens`.
- [ ] Chunk berurutan dalam satu halaman berbagi teks overlap.
- [ ] `chunk_index` deterministik: input sama → output sama persis.
- [ ] `page_number` setiap chunk sesuai halaman asal; halaman kosong tidak menghasilkan chunk.
- [ ] Satu kalimat yang lebih panjang dari `max_tokens` tetap terpotong dengan aman (tidak error).

## Cara review
Baca `chunker.py`, lalu test. Cek contoh output di test untuk satu halaman berbahasa Indonesia.
