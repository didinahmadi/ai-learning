# Keputusan: Penyedia LLM untuk Generate Soal (Phase 2, task 2-1)

**Tanggal pengecekan harga:** 2026-12-08 (langsung dari halaman resmi tiap provider, bukan dari ingatan/model training).
**Status:** ✅ Final — disetujui pemilik produk 2026-12-08.

## Kandidat yang dibandingkan

| Kriteria | Google Gemini (Flash-Lite 3.5) | DeepSeek (V4.1-Flash) | Groq (openai/gpt-oss-20b) |
|---|---|---|---|
| **Free tier** | Ya — input & output gratis di tier Free (rate limit RPM/TPM tidak tercantum jelas di halaman resmi; perlu dicek ulang di halaman rate-limits terpisah sebelum bergantung padanya) | **Tidak ada** — harus bayar sejak request pertama | Tidak ditemukan free-tier limit publik untuk model chat umum |
| **Harga berbayar (per 1M token)** | Input $0.30 / Output $2.50 | Input $0.15–0.30 (off-peak/peak) / Output $0.60–1.20 (off-peak/peak) | Input $0.17 / Output $0.36 |
| **Kualitas Bahasa Indonesia** | Baik (Gemini dikenal multilingual kuat, termasuk Indonesia) | Belum diverifikasi khusus untuk Bahasa Indonesia di riset ini | Model dasarnya (`gpt-oss-20b`, OpenAI open-weight) — kualitas Bahasa Indonesia belum diverifikasi khusus |
| **Output JSON terstruktur** | Didukung (Gemini API punya structured output/JSON mode built-in secara umum; tidak terverifikasi ulang khusus di halaman harga ini) | Tidak ditemukan info di halaman harga; perlu cek dokumentasi API terpisah | Tidak ditemukan di halaman yang dicek; ada halaman docs terpisah `/docs/structured-outputs` yang belum dibaca |
| **Data dipakai untuk training model mereka?** | **Ya** di tier Free, **Tidak** di tier berbayar (dinyatakan eksplisit di halaman resmi) | Tidak ditemukan pernyataan eksplisit — perlu konfirmasi ke ToS/privacy policy sebelum dipakai | Tidak ditemukan pernyataan eksplisit |
| **Context window** | Tidak terverifikasi dari potongan halaman yang terbaca | 1M token | 131K token |
| **Rate limit / kuota** | Tidak tercantum jelas di halaman pricing (perlu cek halaman rate-limits terpisah) | Concurrency: ~2500 (Flash) menurut footnote, bukan limit kuota harian eksplisit | Developer-tier limit tercantum per model di console docs; kolom free-tier tidak termuat saat fetch |
| **Sumber** | aistudio.google.com/docs/pricing (redirect dari ai.google.dev/gemini-api/docs/pricing) | api-docs.deepseek.com/quick_start/pricing | console.groq.com/docs/models, console.groq.com/docs/rate-limits |

## Catatan penting / keterbatasan riset ini

1. **Llama di Groq tidak lagi berharga publik** (`llama-3.1-8b-instant`, `llama-3.3-70b-versatile` kini "Contact Sales") — jadi kandidat Groq yang realistis untuk dipakai tanpa kontak sales adalah `openai/gpt-oss-20b`, bukan Llama seperti asumsi awal.
2. Sejumlah sumber pihak ketiga (blog, agregator harga) soal DeepSeek dan Groq saling kontradiksi; angka pada tabel ini **hanya diambil dari halaman resmi** (api-docs.deepseek.com, console.groq.com, aistudio.google.com), bukan dari agregator.
3. Dukungan **output JSON terstruktur** belum terverifikasi tuntas untuk DeepSeek maupun Groq — perlu pembacaan dokumentasi API lanjutan sebelum implementasi adapter LLM (task 2-4), karena ini syarat wajib di Lingkup task 2-1.
4. **Kualitas Bahasa Indonesia** belum diuji langsung (perlu uji coba nyata dengan prompt soal Bahasa Indonesia sebelum commit penuh — bisa jadi bagian dari task 2-4/2-5 sebagai smoke test awal, bukan diasumsikan dari reputasi umum model).
5. Free tier, bila ada, **tidak dijamin tersedia selamanya** — provider bisa mengubah/menghapus free tier kapan saja (lihat juga kriteria penerimaan task ini).

## Pilihan utama + cadangan (usulan, menunggu persetujuan)

Berdasarkan data di atas, rekomendasi awal:

- **Utama (usulan):** Google Gemini Flash-Lite 3.5 — satu-satunya kandidat dengan free tier nyata untuk mulai development tanpa biaya langsung, dan punya jaminan eksplisit "tidak dipakai untuk training" begitu pindah ke tier berbayar.
- **Cadangan (usulan):** DeepSeek V4.1-Flash — harga berbayar termurah per output token di antara ketiganya, context window besar (1M token), tapi tanpa free tier sama sekali sehingga baru relevan begitu anggaran disetujui.

**Keputusan final (disetujui pemilik produk 2026-12-08):**
- **Utama:** Google Gemini Flash-Lite 3.5.
- **Cadangan:** DeepSeek V4.1-Flash.

## Batas anggaran

**Disetujui: $5 (USD) per bulan**, berlaku untuk seluruh pemakaian generate soal (provider utama + cadangan gabungan).

**Perilaku saat batas tercapai:** generate soal dihentikan otomatis (hard stop, tidak lanjut ke provider cadangan sebagai pengganti otomatis) sampai ada approval manual dari pemilik produk untuk melanjutkan di bulan berjalan. Tidak ada auto-renewal/reset diam-diam sebelum ada pengecekan manual.

**Implikasi implementasi (untuk task 2-4 Adapter LLM dan seterusnya):**
- Perlu mekanisme pelacakan biaya kumulatif per bulan (estimasi dari token usage × harga per provider) sebelum endpoint generate soal dibuka untuk dipakai berulang.
- Saat estimasi biaya bulan berjalan ≥ $5, endpoint generate soal harus menolak request baru dengan error jelas (bukan diam-diam gagal), bukan auto-switch ke DeepSeek tanpa sepengetahuan pemilik produk.
- Ini **sejalan dengan AGENTS.md rule 2** ("Do not over-engineer... do not introduce paid services without explicit agreement") — persetujuan eksplisit ini adalah pemenuhan syarat itu untuk Phase 2.

## Kriteria penerimaan (task 2-1)

- [x] Tabel perbandingan dengan tanggal pengecekan harga.
- [x] Satu pilihan utama + satu cadangan.
- [x] Batas anggaran disetujui pemilik produk ($5/bulan, hard stop + approval manual).
- [x] Catatan: free tier tidak dijamin tersedia selamanya (lihat bagian "Catatan penting" di atas).
