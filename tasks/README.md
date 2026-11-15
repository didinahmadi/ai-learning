# Daftar Task

Setiap file = satu task kecil yang bisa direview sendiri oleh manusia (satu PR per task).
Kerjakan berurutan sesuai nomor. Phase 2 **baru dimulai** setelah Phase 1 memenuhi kriteria PRD §9.

Status: ✅ selesai · 🔄 sedang dikerjakan · ⬜ belum

## Phase 1 — PDF → RAG retrieval

| # | Task | Status |
|---|---|---|
| 1 | [Setup proyek FastAPI](phase-1/1-setup-proyek-fastapi.md) | ✅ |
| 2 | [Skema database Supabase + pgvector](phase-1/2-skema-database-pgvector.md) | ✅ |
| 3 | [Koneksi database dan health check](phase-1/3-koneksi-database-dan-health-check.md) | ✅ |
| 4 | [Validasi dan ekstraksi PDF](phase-1/4-validasi-dan-ekstraksi-pdf.md) | ✅ |
| 5 | [Modul embedding E5 lokal](phase-1/5-modul-embedding-e5.md) | ⬜ |
| 6 | [Chunking teks per halaman](phase-1/6-chunking-teks-per-halaman.md) | ⬜ |
| 7 | [Fungsi database buku dan chunk](phase-1/7-repository-buku-dan-chunk.md) | ⬜ |
| 8 | [Alur ingestion](phase-1/8-orkestrasi-ingestion.md) | ⬜ |
| 9 | [Upload ulang yang aman](phase-1/9-idempotensi-upload-ulang.md) | ⬜ |
| 10 | [Endpoint upload buku](phase-1/10-endpoint-upload-buku.md) | ⬜ |
| 11 | [Endpoint detail buku](phase-1/11-endpoint-detail-buku.md) | ⬜ |
| 12 | [Retrieval pgvector per buku](phase-1/12-retrieval-pgvector-per-buku.md) | ⬜ |
| 13 | [Endpoint pencarian](phase-1/13-endpoint-pencarian.md) | ⬜ |
| 14 | [Uji error dan kegagalan](phase-1/14-uji-error-dan-kegagalan.md) | ⬜ |
| 15 | [Evaluasi relevansi ≥10 kueri](phase-1/15-evaluasi-relevansi-10-kueri.md) | ⬜ |
| 16 | [Dokumentasi dan checklist Phase 1](phase-1/16-dokumentasi-dan-checklist-phase-1.md) | ⬜ |

## Phase 2 — RAG → bank soal (rencana, belum dikerjakan)

| # | Task | Status |
|---|---|---|
| 1 | [Keputusan penyedia LLM dan batas biaya](phase-2/1-keputusan-penyedia-llm-dan-batas-biaya.md) | ⬜ |
| 2 | [Skema tabel questions](phase-2/2-skema-tabel-questions.md) | ⬜ |
| 3 | [Model Pydantic soal](phase-2/3-model-pydantic-soal.md) | ⬜ |
| 4 | [Adapter LLM](phase-2/4-adapter-llm.md) | ⬜ |
| 5 | [Pemilihan konteks sumber](phase-2/5-pemilihan-konteks-sumber.md) | ⬜ |
| 6 | [Prompt dan perlindungan prompt injection](phase-2/6-prompt-dan-konten-tidak-tepercaya.md) | ⬜ |
| 7 | [Validasi output dan retry](phase-2/7-validasi-output-dan-retry.md) | ⬜ |
| 8 | [Cek dukungan sumber dan flag review](phase-2/8-cek-grounding-dan-flag-review.md) | ⬜ |
| 9 | [Service pembuatan soal](phase-2/9-service-generate-soal.md) | ⬜ |
| 10 | [Endpoint generate soal](phase-2/10-endpoint-generate-soal.md) | ⬜ |
| 11 | [Endpoint daftar dan detail soal](phase-2/11-endpoint-daftar-dan-detail-soal.md) | ⬜ |
| 12 | [Endpoint edit dan approve soal](phase-2/12-endpoint-edit-dan-approve-soal.md) | ⬜ |
| 13 | [Penggunaan ulang bank soal](phase-2/13-reuse-bank-soal.md) | ⬜ |
| 14 | [Evaluasi kualitas soal manual](phase-2/14-evaluasi-kualitas-soal-manual.md) | ⬜ |
| 15 | [Dokumentasi dan checklist Phase 2](phase-2/15-dokumentasi-dan-checklist-phase-2.md) | ⬜ |
