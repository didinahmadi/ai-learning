# 4-10 — Undangan kelas via email

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-8, 4-9
**Ukuran review:** sedang, **kritis untuk keamanan**

## Lingkup
- `class_invitations`: `email`, `class_id`, `token_hash`, `expires_at`, `used_at`, `invited_by`.
- Token acak yang kuat (≥ 32 byte); yang disimpan hanya **hash**-nya.
- Berlaku terbatas (misalnya 7 hari) dan **hanya sekali pakai**.
- Saat diterima: email pengguna yang login harus sama dengan email undangan (dan sudah terverifikasi).

## Kriteria penerimaan
- [ ] Test: token kedaluwarsa, sudah dipakai, email berbeda → ditolak.
- [ ] Token tidak tercatat di log.
- [ ] Batas jumlah undangan per jam untuk mencegah spam.
