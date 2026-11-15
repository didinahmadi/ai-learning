# 4-5 — Otorisasi API berdasarkan peran

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-4
**Ukuran review:** sedang

## Lingkup
- Dependency `require_role(org_id, roles)` yang membaca keanggotaan dari database.
- Matriks hak akses (ditulis di dokumen dan diuji):

| Aksi | owner | admin | teacher | student |
|---|---|---|---|---|
| Upload/hapus buku | ✓ | ✓ | ✓ | — |
| Generate/approve soal | ✓ | ✓ | ✓ | — |
| Kelola anggota & kelas | ✓ | ✓ | — | — |
| Mengerjakan kuis kelasnya | ✓ | ✓ | ✓ | ✓ |

## Kriteria penerimaan
- [ ] Test untuk setiap sel matriks.
- [ ] Akses ke resource milik organisasi lain → **404** (bukan 403, supaya keberadaannya tidak bocor).
