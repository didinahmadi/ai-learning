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
- Selesai: Task 1-5 (modul embedding E5 lokal — `app/services/embedding.py`: `embed_passages`, `embed_query`, `count_tokens`, lazy-cached model, cek dimensi 384). Unit test fake-model + test opt-in model asli (`RUN_MODEL_TESTS=1`), keduanya lolos. Benchmark dicatat di `api/README.md` (load 4.60s, embed 100 chunk 0.61s).
- Berhenti di: Siap mulai Task 1-6 (chunking teks per halaman), yang akan memakai `count_tokens()` dari modul ini.
- Langkah pertama berikutnya: Baca `tasks/phase-1/6-chunking-teks-per-halaman.md`, lalu buat `app/services/chunker.py`.

## 2026-11-15
- Selesai: Task 1-1 s.d. 1-4 (setup FastAPI, skema Supabase + pgvector, health check, ekstraksi PDF). Breakdown task Phase 1–4. Pengingat Telegram via n8n (harian 07.00 & 19.00 WIB), perintah /tutup-sesi, dan hook pre-push yang mengirim status otomatis.
- Berhenti di: Siap mulai task 1-5 (modul embedding E5). Pesan Telegram dari jadwal belum terkonfirmasi diterima — cek pengingat 07.00 besok.
- Langkah pertama berikutnya: Baca tasks/phase-1/5-modul-embedding-e5.md, lalu `uv add sentence-transformers` di folder api/.
