# Daftar Task

Setiap file = satu task kecil yang bisa direview sendiri oleh manusia (satu PR per task).
Kerjakan berurutan sesuai nomor. Setiap phase **baru dimulai** setelah checklist akhir phase sebelumnya selesai (Phase 2 butuh kriteria PRD §9).

Status: ✅ selesai · 🔄 sedang dikerjakan · ⬜ belum

## Phase 1 — PDF → RAG retrieval

| # | Task | Status |
|---|---|---|
| 1 | [Setup proyek FastAPI](phase-1/1-setup-proyek-fastapi.md) | ✅ |
| 2 | [Skema database Supabase + pgvector](phase-1/2-skema-database-pgvector.md) | ✅ |
| 3 | [Koneksi database dan health check](phase-1/3-koneksi-database-dan-health-check.md) | ✅ |
| 4 | [Validasi dan ekstraksi PDF](phase-1/4-validasi-dan-ekstraksi-pdf.md) | ✅ |
| 5 | [Modul embedding E5 lokal](phase-1/5-modul-embedding-e5.md) | ✅ |
| 6 | [Chunking teks per halaman](phase-1/6-chunking-teks-per-halaman.md) | ✅ |
| 7 | [Fungsi database buku dan chunk](phase-1/7-repository-buku-dan-chunk.md) | ✅ |
| 8 | [Alur ingestion](phase-1/8-orkestrasi-ingestion.md) | ✅ |
| 9 | [Upload ulang yang aman](phase-1/9-idempotensi-upload-ulang.md) | ✅ |
| 10 | [Endpoint upload buku](phase-1/10-endpoint-upload-buku.md) | ✅ |
| 11 | [Endpoint detail buku](phase-1/11-endpoint-detail-buku.md) | ✅ |
| 12 | [Retrieval pgvector per buku](phase-1/12-retrieval-pgvector-per-buku.md) | ✅ |
| 13 | [Endpoint pencarian](phase-1/13-endpoint-pencarian.md) | ✅ |
| 14 | [Uji error dan kegagalan](phase-1/14-uji-error-dan-kegagalan.md) | ✅ |
| 15 | [Evaluasi relevansi ≥10 kueri](phase-1/15-evaluasi-relevansi-10-kueri.md) | ✅ |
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

## Phase 3 — Frontend minimal + kuis siswa (rencana)

| # | Task | Status |
|---|---|---|
| 1 | [Setup proyek Next.js](phase-3/1-setup-proyek-nextjs.md) | ⬜ |
| 2 | [Koneksi frontend ke FastAPI](phase-3/2-koneksi-frontend-ke-fastapi.md) | ⬜ |
| 3 | [Layar upload dan status buku](phase-3/3-halaman-upload-dan-status-buku.md) | ⬜ |
| 4 | [Layar generate soal](phase-3/4-halaman-generate-soal.md) | ⬜ |
| 5 | [Layar review dan approve soal](phase-3/5-halaman-review-dan-approve-soal.md) | ⬜ |
| 6 | [Skema kuis dan attempt](phase-3/6-skema-kuis-dan-attempt.md) | ⬜ |
| 7 | [Endpoint buat kuis](phase-3/7-endpoint-buat-kuis.md) | ⬜ |
| 8 | [Endpoint ambil kuis tanpa kunci jawaban](phase-3/8-endpoint-ambil-kuis-tanpa-kunci.md) | ⬜ |
| 9 | [Endpoint submit dan penilaian server](phase-3/9-endpoint-submit-dan-penilaian.md) | ⬜ |
| 10 | [Layar mengerjakan kuis](phase-3/10-halaman-mengerjakan-kuis.md) | ⬜ |
| 11 | [Layar hasil kuis](phase-3/11-halaman-hasil-kuis.md) | ⬜ |
| 12 | [Uji alur utama end-to-end](phase-3/12-uji-alur-utama-end-to-end.md) | ⬜ |
| 13 | [Dokumentasi dan checklist Phase 3](phase-3/13-dokumentasi-dan-checklist-phase-3.md) | ⬜ |

## Phase 4 — SaaS untuk bimbel/sekolah (rencana)

| # | Task | Status |
|---|---|---|
| 1 | [Keputusan integrasi autentikasi](phase-4/1-keputusan-integrasi-autentikasi.md) | ⬜ |
| 2 | [Verifikasi token di FastAPI](phase-4/2-verifikasi-token-di-fastapi.md) | ⬜ |
| 3 | [Skema organisasi dan keanggotaan](phase-4/3-skema-organisasi-dan-keanggotaan.md) | ⬜ |
| 4 | [Tambah `organization_id` ke semua data](phase-4/4-migrasi-tenant-key-ke-data.md) | ⬜ |
| 5 | [Otorisasi API per peran](phase-4/5-otorisasi-api-per-peran.md) | ⬜ |
| 6 | [Query dan retrieval terikat organisasi](phase-4/6-query-dan-retrieval-terikat-organisasi.md) | ⬜ |
| 7 | [Kebijakan RLS](phase-4/7-kebijakan-rls.md) | ⬜ |
| 8 | [Skema dan manajemen kelas](phase-4/8-skema-dan-manajemen-kelas.md) | ⬜ |
| 9 | [Layanan pengiriman email](phase-4/9-layanan-pengiriman-email.md) | ⬜ |
| 10 | [Undangan kelas via email](phase-4/10-undangan-kelas-via-email.md) | ⬜ |
| 11 | [Login dan sesi di frontend](phase-4/11-login-dan-sesi-di-frontend.md) | ⬜ |
| 12 | [UI organisasi, kelas, dan undangan](phase-4/12-ui-organisasi-kelas-undangan.md) | ⬜ |
| 13 | [Pencatatan penggunaan dan batas](phase-4/13-pencatatan-penggunaan-dan-batas.md) | ⬜ |
| 14 | [Worker asinkron (bersyarat)](phase-4/14-worker-asinkron-jika-terukur.md) | ⬜ |
| 15 | [Hardening dan deployment pilot](phase-4/15-hardening-dan-deployment-pilot.md) | ⬜ |
| 16 | [Uji keamanan dan isolasi tenant](phase-4/16-uji-keamanan-dan-isolasi-tenant.md) | ⬜ |
| 17 | [Evaluasi pilot dan keputusan billing](phase-4/17-evaluasi-pilot-dan-keputusan-billing.md) | ⬜ |
| 18 | [Dokumentasi dan checklist Phase 4](phase-4/18-dokumentasi-dan-checklist-phase-4.md) | ⬜ |
