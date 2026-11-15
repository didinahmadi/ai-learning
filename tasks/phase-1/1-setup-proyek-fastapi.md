# 1-1 — Setup proyek FastAPI

**Status:** ✅ Selesai
**Bergantung pada:** —
**Ukuran review:** kecil

## Tujuan
Menyiapkan kerangka proyek backend Python yang bisa dijalankan lokal, dengan Swagger di `/docs` sebagai UI pengembangan.

## Lingkup
- `api/pyproject.toml` dikelola dengan `uv`, Python 3.11+ (dipakai 3.12).
- `app/config.py`: konfigurasi dari `api/.env` (`DATABASE_URL`, `MAX_UPLOAD_MB`, `MAX_PDF_PAGES`, `ALLOW_REMOTE_ACCESS`).
- `app/main.py`: pembuatan aplikasi + **pembatas akses lokal** (klien selain 127.0.0.1/::1 ditolak 403).
- `.gitignore` (mengabaikan `.env`, PDF, bobot model, `.venv`) dan `api/.env.example`.
- `api/README.md` berisi cara setup, menjalankan, dan test.

## Di luar lingkup
Login/autentikasi, Docker, CI, frontend.

## Keputusan penting
- **Pembatas akses lokal sebagai pengaman tambahan:** Phase 1 tidak punya login, jadi selain uvicorn hanya mendengarkan di `127.0.0.1`, middleware juga menolak klien dari luar mesin.
- `DATABASE_URL` disimpan sebagai `SecretStr` supaya password tidak muncul di log atau error.

## Kriteria penerimaan
- [x] `uv sync` lalu `uv run uvicorn app.main:app --reload` (dari folder `api/`) berjalan.
- [x] `GET /health` → `{"status":"ok"}`.
- [x] Permintaan dari IP non-lokal → 403.
- [x] `.env` tidak bisa ter-commit (ada di `.gitignore`).

## Cara review
1. Baca `app/main.py` (±50 baris) dan `app/config.py`.
2. Jalankan `uv run pytest tests/test_app.py`.

## Bukti
`tests/test_app.py` lolos (cek health, klien lokal/remote, nilai default config, password tidak bocor di repr).
