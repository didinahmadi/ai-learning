# 4-7 — Kebijakan RLS sebagai lapisan pertahanan kedua

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-6
**Ukuran review:** sedang (SQL, review dengan teliti)

## Tujuan
Jika ada bug di pengecekan API, database tetap menolak akses lintas organisasi.

## Lingkup
- Policy RLS berdasarkan keanggotaan (`auth.uid()` ada di `memberships` organisasi tersebut).
- Putuskan: backend tetap terhubung sebagai `postgres` (melewati RLS, jadi pengecekan API adalah yang utama), atau memakai role terbatas + `set_config` per request supaya RLS ikut berlaku.
- Data API Supabase (PostgREST) tetap tertutup kecuali memang dibutuhkan.

## Kriteria penerimaan
- [ ] Test SQL: pengguna organisasi A tidak bisa `select` data organisasi B lewat REST Supabase.
- [ ] Linter keamanan Supabase (Security Advisor) tidak menunjukkan peringatan kritis.
