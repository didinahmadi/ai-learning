# 4-16 — Uji keamanan dan isolasi tenant

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-15
**Ukuran review:** dokumen + test

## Lingkup
- Uji manual dengan dua akun di dua organisasi: coba akses ID buku/soal/kuis/kelas milik organisasi lain lewat API langsung.
- Siswa mencoba endpoint guru.
- Upload file berbahaya (PDF besar, PDF rusak, PDF berisi "instruksi" prompt injection).
- Jalankan `/security-review` atau minta review keamanan dari pihak lain.

## Kriteria penerimaan
- [ ] Semua temuan kritis/tinggi diperbaiki sebelum pilot.
- [ ] Hasil uji ditulis di `docs/security/phase-4-review.md`.
