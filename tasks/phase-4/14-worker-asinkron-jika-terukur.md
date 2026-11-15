# 4-14 — Worker asinkron (hanya jika pengukuran membuktikan perlu)

**Status:** ⬜ Belum dikerjakan (bersyarat)
**Bergantung pada:** 4-13
**Ukuran review:** sedang

## Tujuan
Memindahkan ingestion dan generate soal keluar dari request HTTP **hanya jika** waktu tunggu atau jumlah pengguna bersamaan terbukti bermasalah.

## Lingkup
- Ukur dulu: waktu ingestion PDF 30 halaman dan generate 10 soal di server target.
- Jika perlu: antrean berbasis database (tabel `jobs` + `SELECT … FOR UPDATE SKIP LOCKED`) dengan worker Python terpisah.
- Celery + Redis **hanya** jika antrean berbasis database terbukti tidak cukup (PRD §6).

## Kriteria penerimaan
- [ ] Data pengukuran dicatat sebelum keputusan diambil.
- [ ] Job yang gagal bisa dicoba ulang tanpa menggandakan data.
