# 1-8 — Alur ingestion (PDF → chunk → embedding → database)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-4, 1-5, 1-6, 1-7
**Ukuran review:** sedang

## Tujuan
Satu fungsi yang menjalankan seluruh alur indexing secara berurutan dan mengatur status buku dengan benar.

## Lingkup
`app/services/ingestion.py`: `ingest_pdf(data, filename, settings) -> Book`
1. Validasi + ekstraksi (`extract_pdf`); PDF yang ditolak tidak membuat record.
2. Hitung SHA-256.
3. Buat record `books` dengan status `processing`.
4. Chunking → embedding → `replace_chunks`.
5. Status `ready` **hanya setelah** semua chunk tersimpan; jika ada kegagalan → `failed` dengan pesan aman.
- Judul diambil dari nama file; nama file dibersihkan (tanpa path, panjang dibatasi).

## Di luar lingkup
Penanganan duplikat (task 1-9), endpoint HTTP (task 1-10), antrean/background job.

## Kriteria penerimaan
- [ ] Test dengan embedding palsu + database palsu/opt-in: status akhir `ready`, `chunk_count` sesuai.
- [ ] Error saat embedding → status `failed`, `error_message` tidak berisi stack trace/rahasia.
- [ ] Log tidak berisi isi buku.

## Cara review
Ikuti alurnya dari atas ke bawah; pastikan tidak ada jalur di mana buku bisa berstatus `ready` tanpa chunk.
