# Pengingat Telegram via n8n

Mac mengirim ringkasan progres ke n8n setiap selesai sesi kerja. n8n mengirim pengingat
ke Telegram **setiap hari jam 07.00 dan 19.00 WIB**. Pengingat 19.00 dilewati jika hari itu Anda sudah bekerja.

```
Mac: scripts/report_status.py ──POST──▶ n8n Webhook ──▶ simpan status
                                        n8n Jadwal ──▶ susun pesan ──▶ Telegram
```

Yang dikirim hanya ringkasan: fase, jumlah task, judul task berikutnya, dan catatan dari `tasks/LOG.md`.

## Setup (±15 menit, sekali saja)

### 1. Bot Telegram
1. Di Telegram, chat **@BotFather** → `/newbot` → ikuti langkahnya → simpan **token**-nya.
2. Buka chat dengan bot baru Anda dan kirim pesan apa saja (misalnya `halo`).
3. Di browser, buka `https://api.telegram.org/bot<TOKEN>/getUpdates`.
   Cari `"chat":{"id": 123456789` → angka itu adalah **chat_id** Anda.

> Token bot = password. Jangan di-commit atau dibagikan.

### 2. n8n
1. **Workflows → Import from File** → pilih `scripts/n8n-reminder-workflow.json`.
2. Buat secret di Mac: `openssl rand -hex 32` dan salin hasilnya.
3. Node **Terima Status (Webhook)** → Credential → *Create new* **Header Auth**:
   - Name: `X-Reminder-Secret`
   - Value: secret dari langkah 2
4. Node **Kirim Telegram** → Credential → *Create new* **Telegram API** (isi token bot),
   lalu ganti `GANTI_DENGAN_CHAT_ID` dengan chat_id Anda.
5. Cek **Workflow Settings → Timezone = Asia/Jakarta**.
6. **Save**, lalu aktifkan toggle **Active**.
7. Buka node Webhook → tab **Production URL** → salin URL-nya
   (bentuknya `https://<n8n-anda>/webhook/self-learning-status`).

> Versi n8n berbeda-beda. Jika ada node yang bertanda peringatan setelah import, buka node
> tersebut dan simpan ulang; parameternya sederhana.

### 3. Mac
```bash
cd /Volumes/DATA/DOCKER/self-learning
cp scripts/.env.example scripts/.env     # isi URL + secret yang sama
python3 scripts/report_status.py         # harus muncul: Terkirim ke n8n (HTTP 200)
```

## Rutinitas akhir sesi (2 menit)
1. Tambahkan entri baru **di atas** `tasks/LOG.md` (Selesai / Berhenti di / Langkah pertama berikutnya).
2. Ubah status task di `tasks/README.md` (⬜ → 🔄 → ✅).
3. Jalankan `python3 scripts/report_status.py`.

Jika Anda bekerja bersama Claude Code, cukup minta: **"tutup sesi"**. Claude akan mengerjakan ketiga langkah di atas.

## Otomatis saat `git push`
Hook `.githooks/pre-push` mengirim status setiap kali Anda push, dan menandai **hari ini sudah bekerja**
(pengingat 19.00 dilewati). Push tidak pernah gagal karena hook ini.

Aktifkan sekali per clone:
```bash
git config core.hooksPath .githooks
```

Hook **tidak** menulis catatan di `LOG.md`. Kalau hari ini belum ada entri, muncul peringatan saat push.
Catatan "berhenti di" tetap perlu ditulis lewat "tutup sesi".

## Isi pesan

| Jeda sejak sesi terakhir | Pesan |
|---|---|
| 0 hari (hari ini sudah bekerja) | Tidak dikirim |
| 1–3 hari | "Jaga momentumnya 💪" |
| 4–7 hari | "25 menit saja hari ini?" |
| > 7 hari | ⚠️ Ajakan "hari minimum": cukup buka proyek dan jalankan tes |

Contoh:
```
📚 self-learning — Phase 1: 4/16 task selesai
Terakhir kerja 2 hari lalu. Jaga momentumnya 💪

➡️ Task berikutnya: 1-5 Modul embedding E5 lokal
📍 Berhenti di: Siap mulai task 1-5 (modul embedding E5).
👉 Langkah pertama: Baca tasks/phase-1/5-modul-embedding-e5.md, ...
```

## Catatan & troubleshooting
- **Status hanya tersimpan saat workflow Active.** n8n tidak menyimpan *static data* pada
  eksekusi "Test workflow" atau URL test webhook. Selalu pakai **Production URL**.
- **Setelah mengedit/menyimpan workflow di editor n8n, jalankan lagi `python3 scripts/report_status.py`.**
  Editor bisa menyimpan salinan *static data* yang lama dan menimpa status terbaru.
- *Susun Pesan* menampilkan "No output data returned" = disengaja: status bertanggal hari ini
  (sudah bekerja) atau semua phase selesai, jadi tidak ada pesan yang dikirim.
- `HTTP 403`: secret di `scripts/.env` tidak sama dengan Header Auth di n8n.
- `HTTP 404`: workflow belum Active, atau URL yang dipakai URL test.
- Mengubah jadwal: node **Jadwal** → cron `0 7,19 * * *` (menit jam hari-bulan bulan hari-minggu).
- Status terakhir hari ini bertanggal hari ini, jadi pengingat **pertama** baru muncul
  di jadwal berikutnya setelah hari ini.
