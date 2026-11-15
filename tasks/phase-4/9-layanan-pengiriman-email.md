# 4-9 — Layanan pengiriman email

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-1
**Ukuran review:** kecil

## Lingkup
- Pilih penyedia email transaksional (cek harga dan batas terbaru).
- Konfigurasi domain: SPF, DKIM, DMARC.
- Adapter `send_email()` yang bisa diganti + versi palsu untuk test.
- Template undangan berbahasa Indonesia.

## Kriteria penerimaan
- [ ] Email test sampai di inbox (bukan spam) untuk Gmail.
- [ ] Kredensial email hanya ada di `.env` server.
