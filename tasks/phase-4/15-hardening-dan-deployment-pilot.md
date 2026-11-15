# 4-15 — Hardening keamanan dan deployment pilot

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-2 s.d. 4-13
**Ukuran review:** sedang

## Lingkup
- Pembatas akses lokal Phase 1 diganti dengan autentikasi wajib (bukan sekadar dimatikan).
- HTTPS, CORS hanya untuk domain produksi, header keamanan.
- Batas jumlah request untuk upload, generate, login, dan undangan.
- Secret di environment server; rotasi password database Supabase sebelum go-live.
- Backup database (cek fitur backup sesuai paket Supabase) dan uji restore.
- Cek RAM server: model embedding membutuhkan memori; pastikan cukup untuk VPS target.
- Monitoring error dasar dan log tanpa isi buku/token.

## Kriteria penerimaan
- [ ] Checklist hardening diisi dengan bukti.
- [ ] Restore backup berhasil diuji.
- [ ] Pemakaian RAM dan CPU saat ingestion tercatat.
