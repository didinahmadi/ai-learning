# 2-1 — Keputusan penyedia LLM dan batas biaya

**Status:** ✅ Selesai — lihat `docs/decisions/llm-provider.md`
**Bergantung pada:** Phase 1 selesai
**Ukuran review:** dokumen keputusan (tanpa kode)

## Tujuan
Memilih LLM untuk membuat soal **sebelum** menulis kode, berdasarkan biaya, kualitas bahasa Indonesia, dan syarat layanan.

## Lingkup
- Bandingkan 2–3 kandidat (opsi free tier atau berbiaya rendah). **Cek harga dan batas terbaru secara langsung**; jangan mengandalkan ingatan.
- Kriteria: kualitas bahasa Indonesia, dukungan output JSON terstruktur, batas rate/kuota, syarat penggunaan data (apakah prompt dipakai untuk melatih model?), harga per 1.000 soal.
- Tentukan **batas anggaran** yang eksplisit (misalnya per hari/bulan) dan apa yang terjadi bila batas tercapai.
- Tulis hasilnya di `docs/decisions/llm-provider.md`.

## Kriteria penerimaan
- [x] Tabel perbandingan dengan tanggal pengecekan harga.
- [x] Satu pilihan utama + satu cadangan. (Gemini Flash-Lite 3.5 utama, DeepSeek V4.1-Flash cadangan)
- [x] Batas anggaran disetujui pemilik produk. ($5/bulan, hard stop + approval manual)
- [x] Catatan: free tier tidak dijamin tersedia selamanya.
