# 1-4 — Validasi dan ekstraksi teks PDF per halaman

**Status:** ✅ Selesai
**Bergantung pada:** 1-1
**Ukuran review:** sedang (±130 baris kode + ±100 baris test)

## Tujuan
Fungsi murni: bytes PDF masuk → teks per halaman (nomor halaman mulai dari 1) keluar, atau error yang jelas. Belum memakai database atau endpoint.

## Lingkup
- `app/services/pdf_extractor.py`: `extract_pdf()`, `normalize_text()`, `PdfValidationError(code, message)`.
- `tests/pdf_factory.py`: membuat PDF kecil di memori (tidak ada file PDF di repo).
- Dependensi baru: `pypdf`.

## Kode error
`empty_file`, `file_too_large`, `not_pdf`, `invalid_pdf`, `encrypted_pdf`, `no_pages`, `too_many_pages`, `page_extraction_failed`, `no_extractable_text`.

## Keputusan penting
- Halaman kosong tetap dicatat (teks `""`) supaya nomor halaman tidak bergeser.
- Semua PDF terenkripsi ditolak, termasuk yang berpassword kosong.
- PDF dianggap hasil scan jika total huruf/angka < 50.
- Normalisasi hanya merapikan spasi: NFC (bukan NFKC, supaya `mc²` tetap), huruf gabungan `ﬁ` → `fi`, tanda hubung di ujung baris **dipertahankan** (`anak-\nanak` → `anak-anak`).

## Kriteria penerimaan
- [x] PDF 3 halaman dengan halaman 2 kosong → halaman 1, 2, 3 dengan teks yang benar.
- [x] Setiap kode error memiliki test.
- [x] Tes normalisasi untuk kata ulang Indonesia, huruf gabungan, dan superscript.

## Cara review
Baca `pdf_extractor.py` dari atas ke bawah, lalu `tests/test_pdf_extractor.py`. Jalankan `uv run pytest tests/test_pdf_extractor.py`.

## Catatan risiko
Buku teks dengan beberapa halaman gambar tetap lolos; halaman-halaman itu tidak bisa dicari. Perilaku ini disengaja.
