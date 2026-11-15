# 4-11 — Login dan sesi di frontend

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-2
**Ukuran review:** sedang

## Lingkup
- Halaman login/daftar memakai Supabase Auth (hanya *anon key* di browser, tidak pernah *service role key*).
- Token dikirim ke FastAPI di header `Authorization: Bearer`.
- Halaman terlindungi akan mengalihkan ke login; tampilan disesuaikan dengan peran.
- Pemilih organisasi jika pengguna menjadi anggota lebih dari satu organisasi.

## Kriteria penerimaan
- [ ] *Service role key* tidak ada di bundle frontend (dicek dengan pencarian di hasil build).
- [ ] Logout menghapus sesi.
