# 4-13 — Pencatatan penggunaan dan batas per organisasi

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-6
**Ukuran review:** kecil

## Lingkup
- `usage_events`: `organization_id`, `type` (book_ingested, pages_processed, questions_generated, llm_tokens), `amount`, `created_at`.
- Batas per organisasi (bisa dikonfigurasi): jumlah buku, halaman per bulan, soal per bulan.
- Melebihi batas → 429 dengan pesan yang jelas.

## Kriteria penerimaan
- [ ] Penggunaan tercatat di setiap ingestion dan generate.
- [ ] Batas diuji: tepat di batas boleh, melebihi batas ditolak.
