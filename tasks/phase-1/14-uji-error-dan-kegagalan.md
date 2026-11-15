# 1-14 — Uji error dan kegagalan database/model

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-10, 1-13
**Ukuran review:** kecil (mayoritas test)

## Tujuan
Memastikan setiap kegagalan menghasilkan pesan yang jelas dan status buku yang konsisten.

## Skenario yang diuji
- [ ] Database mati saat upload → 503, tidak ada buku yang tertinggal berstatus `ready`.
- [ ] Database mati di tengah penyimpanan chunk → transaksi di-rollback, buku `failed`.
- [ ] Model embedding gagal dimuat → buku `failed` dengan pesan aman.
- [ ] Respons error tidak pernah berisi stack trace, connection string, atau isi buku.
- [ ] Format error seragam di semua endpoint.

## Cara review
Baca daftar test; setiap skenario di atas harus memiliki test sendiri.
