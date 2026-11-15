# 2-4 — Adapter LLM yang bisa diganti

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-1, 2-3
**Ukuran review:** kecil

## Tujuan
Kode pembuatan soal tidak bergantung langsung pada satu penyedia LLM.

## Lingkup
- Interface kecil: `generate(system_prompt, user_content, json_schema) -> str`.
- Satu implementasi untuk penyedia terpilih (2-1) + `FakeLLM` untuk test (tanpa jaringan).
- API key di `.env` saja; timeout dan batas token per panggilan.
- Pencatat penggunaan sederhana (jumlah panggilan/token) untuk memantau anggaran.

## Kriteria penerimaan
- [ ] Semua test unit memakai `FakeLLM`; panggilan ke API asli hanya lewat test opt-in.
- [ ] API key tidak pernah muncul di log/error.
- [ ] Panggilan ditolak bila batas anggaran harian tercapai.
