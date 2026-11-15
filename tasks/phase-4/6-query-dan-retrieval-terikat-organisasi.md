# 4-6 — Semua query dan retrieval dibatasi per organisasi

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-5
**Ukuran review:** sedang

## Lingkup
- Setiap fungsi repository menerima `organization_id` dan memakainya di `WHERE`.
- Pencarian vektor: `WHERE organization_id = %s AND book_id = %s`.
- Konteks pembuatan soal hanya mengambil chunk dari organisasi pemilik.

## Kriteria penerimaan
- [ ] Test isolasi: data dua organisasi; setiap endpoint dicoba dengan pengguna organisasi lain → tidak ada data yang bocor.
- [ ] Tidak ada fungsi repository tanpa parameter `organization_id` (dicek saat review).
