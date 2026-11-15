# 4-2 — Verifikasi token di FastAPI

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-1
**Ukuran review:** kecil, tetapi **kritis untuk keamanan**

## Lingkup
- Dependency `get_current_user()`: verifikasi tanda tangan, `exp`, `aud`, `iss`; tolak algoritma `none`.
- Tabel `users` (profil: `id` = id Supabase Auth, nama, email) diisi saat login pertama.
- Semua endpoint wajib login, kecuali `/health`.

## Kriteria penerimaan
- [ ] Test: tanpa token, token kedaluwarsa, tanda tangan salah, audience salah → 401.
- [ ] Token tidak pernah dicatat di log.
