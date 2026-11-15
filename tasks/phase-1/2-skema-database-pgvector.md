# 1-2 — Skema database Supabase + pgvector

**Status:** ✅ Selesai (sudah diterapkan di Supabase, pgvector 0.8.2)
**Bergantung pada:** —
**Ukuran review:** kecil (1 file SQL)

## Tujuan
Membuat dua tabel Phase 1, `books` dan `book_chunks`, dengan kolom vektor 384 dimensi.

## Lingkup
- `sql/001_initial.sql` (aman dijalankan berulang kali).
- Ekstensi `vector`, tabel `books`, tabel `book_chunks`, trigger `updated_at`.
- Constraint: `sha256` unik dan berformat 64 hex, `status` ∈ {processing, ready, failed}, `page_number >= 1`, `content` tidak kosong, `embedding vector(384) not null`, `unique (book_id, chunk_index)`.
- RLS diaktifkan **tanpa policy** + `revoke` dari role `anon`/`authenticated`.

## Di luar lingkup
Index ANN (HNSW/IVFFlat), kolom tenant/organisasi, tabel soal.

## Keputusan penting
- **RLS tanpa policy:** tanpa RLS, tabel di schema `public` bisa dibaca siapa saja yang memegang *anon key* Supabase lewat REST API. Backend terhubung sebagai pemilik tabel, jadi tidak terdampak RLS.
- **Tanpa index `book_id` terpisah:** index dari `unique (book_id, chunk_index)` sudah diawali `book_id`.
- **Tanpa index vektor:** pencarian exact untuk satu buku sudah cepat pada skala POC.

## Kriteria penerimaan
- [x] Script berjalan tanpa error di Supabase SQL Editor.
- [x] Menjalankan ulang tidak menimbulkan error.
- [x] Vektor 383 dimensi ditolak; `(book_id, chunk_index)` ganda ditolak.

## Cara review
Baca `sql/001_initial.sql` (±100 baris, sudah diberi komentar). Cek di Supabase: Table Editor → kedua tabel bertanda "RLS enabled".

## Bukti
`RUN_SUPABASE_TESTS=1 uv run pytest -m integration` → 2 lolos.
