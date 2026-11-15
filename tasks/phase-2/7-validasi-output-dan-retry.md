# 2-7 — Validasi output JSON dan retry terbatas

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 2-3, 2-4
**Ukuran review:** kecil

## Tujuan
Output LLM yang rusak tidak pernah masuk ke database.

## Lingkup
- Parse JSON → validasi dengan `GeneratedQuestion`.
- Gagal → retry maksimal N kali (default 2) dengan pesan error validasi; setelah itu soal dibuang dan dicatat.
- `source_chunk_ids` harus merupakan bagian dari chunk yang benar-benar dikirim (dilarang mengarang ID).

## Kriteria penerimaan
- [ ] Test dengan `FakeLLM`: JSON rusak → retry → berhasil; selalu rusak → berhenti setelah N kali.
- [ ] `chunk_id` yang tidak ada di konteks → soal ditolak.
