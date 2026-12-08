# 1-12 — Retrieval pgvector yang dibatasi per buku

**Status:** ✅ Selesai
**Bergantung pada:** 1-5, 1-7
**Ukuran review:** kecil (1 query SQL + test)

## Tujuan
Mencari chunk yang paling mirip dengan kueri, **hanya di dalam satu buku**.

## Lingkup
`app/services/retriever.py`: `search_chunks(conn, book_id, query_embedding, top_k)`
```sql
select id, chunk_index, page_number, content,
       embedding <=> %s::vector as distance
from book_chunks
where book_id = %s
order by embedding <=> %s::vector
limit %s;
```

## Keputusan yang perlu disetujui reviewer
- Operator `<=>` = **jarak kosinus** pgvector (0 = identik, 2 = berlawanan). Sudah dicek di dokumentasi pgvector 0.8.
- Respons menampilkan `distance` dan juga `similarity = 1 - distance`, keduanya didefinisikan di dokumentasi API.
- Skor hanya diagnostik pencarian, **bukan** bukti jawaban benar.

## Kriteria penerimaan
- [x] Test integrasi: dua buku dengan isi berbeda, kueri ke buku A **tidak pernah** mengembalikan chunk buku B. (opt-in, `RUN_SUPABASE_TESTS=1`, lihat `tests/test_supabase_integration.py::test_search_chunks_never_crosses_books`)
- [x] Urutan hasil dari yang paling mirip.
- [x] `top_k` dibatasi (maks. 20).
