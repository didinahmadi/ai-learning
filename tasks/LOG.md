# Log Sesi Kerja

Entri terbaru di **paling atas**. Tulis di akhir setiap sesi (2 menit saja), lalu jalankan:

```bash
python3 scripts/report_status.py
```

Format setiap entri:

```
## YYYY-MM-DD
- Selesai: <apa yang selesai hari ini>
- Berhenti di: <posisi terakhir / yang membingungkan>
- Langkah pertama berikutnya: <satu aksi konkret untuk memulai sesi berikutnya>
```

---

## 2026-11-30
- Selesai: Task 1-6 (chunking teks per halaman — `app/services/chunker.py`: `chunk_pages(pages, max_tokens, overlap_tokens, count_tokens) -> list[Chunk]`). Memotong di batas paragraf dulu, lalu kalimat, lalu kata jika terpaksa; overlap dibawa dari ekor chunk sebelumnya; chunk tidak melintasi halaman; halaman kosong dilewati; `chunk_index` deterministik. 7 unit test pakai tokenizer palsu (hitung kata) lolos; didemokan juga dengan `count_tokens` asli dari E5 pada contoh teks Indonesia (lihat output sesi: overlap dan pemotongan kalimat terlihat jelas).
- Selesai (sesi sebelumnya): Task 1-5 (modul embedding E5 lokal — `app/services/embedding.py`: `embed_passages`, `embed_query`, `count_tokens`, lazy-cached model, cek dimensi 384). Unit test fake-model + test opt-in model asli (`RUN_MODEL_TESTS=1`), keduanya lolos. Benchmark dicatat di `api/README.md` (load 4.60s, embed 100 chunk 0.61s).
- Berhenti di: Siap mulai Task 1-7 (fungsi database buku dan chunk / repository layer) untuk menyimpan hasil `chunk_pages()` + embedding ke Supabase.
- Langkah pertama berikutnya: Baca `tasks/phase-1/7-repository-buku-dan-chunk.md`, lalu buat `app/services/` atau `app/db.py` fungsi insert/select untuk tabel `books` dan `book_chunks` (parameterized queries, constraint unik `(book_id, chunk_index)`).

## 2026-11-15
- Selesai: Task 1-1 s.d. 1-4 (setup FastAPI, skema Supabase + pgvector, health check, ekstraksi PDF). Breakdown task Phase 1–4. Pengingat Telegram via n8n (harian 07.00 & 19.00 WIB), perintah /tutup-sesi, dan hook pre-push yang mengirim status otomatis.
- Berhenti di: Siap mulai task 1-5 (modul embedding E5). Pesan Telegram dari jadwal belum terkonfirmasi diterima — cek pengingat 07.00 besok.
- Langkah pertama berikutnya: Baca tasks/phase-1/5-modul-embedding-e5.md, lalu `uv add sentence-transformers` di folder api/.
