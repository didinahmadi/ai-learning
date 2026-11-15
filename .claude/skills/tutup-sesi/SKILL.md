---
name: tutup-sesi
description: Tutup sesi kerja proyek self-learning - tulis entri tasks/LOG.md, perbarui status task di tasks/README.md, lalu kirim status ke n8n (pengingat Telegram). Gunakan saat pengguna berkata "tutup sesi" atau selesai bekerja.
---

# Tutup sesi

Jalankan langkah berikut berurutan. Bahasa: Indonesia.

1. **Ringkas sesi ini** dari percakapan dan perubahan file:
   - Selesai: apa yang benar-benar selesai (jangan klaim test lolos jika tidak dijalankan).
   - Berhenti di: posisi terakhir / hal yang masih membingungkan.
   - Langkah pertama berikutnya: SATU aksi konkret dan kecil (misalnya "buka file X, tulis test Y").
   Jika sesi ini tidak ada di percakapan (pengguna bekerja sendiri), tanyakan ketiga hal itu secara singkat.

2. **Tambahkan entri di PALING ATAS** daftar entri `tasks/LOG.md` (tepat setelah garis `---`), format:
   ```
   ## YYYY-MM-DD
   - Selesai: ...
   - Berhenti di: ...
   - Langkah pertama berikutnya: ...
   ```
   Jika sudah ada entri bertanggal hari ini, perbarui entri itu (jangan buat duplikat).

3. **Perbarui status** di `tasks/README.md`: ⬜ → 🔄 untuk task yang sedang dikerjakan, → ✅ untuk task yang kriteria penerimaannya terpenuhi. Perbarui juga `**Status:**` di file task terkait.

4. **Kirim status**: `python3 scripts/report_status.py` dari root proyek.
   - HTTP 200 → beri tahu pengguna.
   - Gagal → tampilkan pesan error; jangan tampilkan isi `scripts/.env`.

5. Tutup dengan 2–3 baris: apa yang dicatat, dan langkah pertama sesi berikutnya.
