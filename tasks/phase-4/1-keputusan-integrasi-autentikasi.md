# 4-1 — Keputusan integrasi autentikasi

**Status:** ⬜ Belum dikerjakan (menunggu Phase 3 selesai)
**Bergantung pada:** Phase 3 selesai
**Ukuran review:** dokumen keputusan (tanpa kode)

## Tujuan
Memastikan cara login dan cara FastAPI memverifikasi pengguna sebelum menulis kode. PRD menyebut Supabase Auth "menunggu keputusan akhir".

## Lingkup
Tulis `docs/decisions/autentikasi.md` yang menjawab:
- Supabase Auth atau alternatif lain? Metode login apa saja (email + password, magic link, Google)?
- Bagaimana FastAPI memverifikasi token (JWT Supabase via JWKS/secret, validasi `aud`, `exp`, `iss`)?
- Dari mana peran pengguna dibaca: **dari database kita**, bukan dari klaim token yang bisa diubah pengguna.
- Bagaimana menangani logout, token kedaluwarsa, dan refresh.

## Kriteria penerimaan
- [ ] Keputusan disetujui pemilik produk.
- [ ] Batas free tier Supabase Auth dicek ulang dan tanggal pengecekan dicatat.
