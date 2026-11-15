# 1-5 — Modul embedding E5 lokal

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-1
**Ukuran review:** kecil (±60 baris kode + test)

## Tujuan
Satu modul yang bertanggung jawab atas model `intfloat/multilingual-e5-small`, supaya proses indexing dan pencarian **pasti** memakai model, prefix, dan normalisasi yang sama.

## Lingkup
- Dependensi baru: `sentence-transformers` (ikut mengunduh torch, ukurannya besar).
- `app/services/embedding.py`:
  - `embed_passages(texts) -> list[list[float]]` memakai prefix `passage: `.
  - `embed_query(text) -> list[float]` memakai prefix `query: `.
  - `count_tokens(text)` untuk chunker.
  - Model dimuat sekali (lazy, di-cache), `normalize_embeddings=True`.
- Konstanta `EMBEDDING_MODEL` dan `EMBEDDING_DIM = 384` (bukan konfigurasi: skema terkunci di 384).
- Cek saat model dimuat: dimensi output harus 384, jika tidak langsung error.

## Di luar lingkup
GPU, batching asinkron, API embedding berbayar.

## Kriteria penerimaan
- [ ] Test unit memakai model palsu (tanpa unduhan) untuk memeriksa prefix dan urutan output.
- [ ] Test opt-in (`RUN_MODEL_TESTS=1`) dengan model asli: dimensi 384, panjang vektor ≈ 1.0, kalimat Indonesia yang mirip menghasilkan skor lebih tinggi daripada kalimat yang tidak berhubungan.
- [ ] Bobot model tidak tersimpan di repo (cache Hugging Face di luar repo).
- [ ] Waktu muat model dan waktu embedding untuk 100 chunk dicatat di README.

## Cara review
Pastikan prefix `passage: `/`query: ` hanya ditulis di satu tempat.
