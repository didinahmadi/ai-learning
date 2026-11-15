# 1-16 — Dokumentasi dan checklist akhir Phase 1

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** semua task Phase 1
**Ukuran review:** dokumen

## Tujuan
Menutup Phase 1 dengan bukti yang bisa diperiksa terhadap Definition of Done di PRD §3.7.

## Lingkup
- Perbarui `api/README.md`: alur lengkap upload → detail → search, contoh request/respons.
- Catat ukuran resource: RAM saat model dimuat, waktu ingestion untuk PDF 20 halaman.
- Daftar lisensi dependensi (pypdf, sentence-transformers, torch, model E5, fastapi, psycopg).
- Centang setiap butir di PRD §3.7 dengan tautan ke bukti (test/dokumen eval).

## Kriteria penerimaan
- [ ] Semua butir PRD §3.7 tercentang dengan bukti.
- [ ] `uv run pytest` lolos; test integrasi dijalankan dan hasilnya dicatat.
- [ ] Keputusan lanjut/tidak ke Phase 2 ditulis secara eksplisit.
