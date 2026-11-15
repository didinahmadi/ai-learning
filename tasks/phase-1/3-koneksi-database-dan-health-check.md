# 1-3 — Koneksi database dan health check

**Status:** ✅ Selesai
**Bergantung pada:** 1-1, 1-2
**Ukuran review:** kecil

## Tujuan
Memastikan aplikasi bisa terhubung ke Supabase, dengan semua akses database terpusat di satu modul.

## Lingkup
- `app/db.py`: `get_connection()` (koneksi singkat per request, `psycopg`) dan `check_database()`.
- `GET /health/db`: menampilkan versi pgvector dan tabel yang belum ada.
- Test integrasi opt-in `tests/test_supabase_integration.py` (semua perubahan di-rollback).

## Di luar lingkup
Connection pool (ditambahkan hanya jika pengukuran menunjukkan perlu).

## Keputusan penting
- `prepare_threshold=None` supaya kode tetap jalan lewat transaction pooler Supabase (port 6543).
- Saat gagal konek, yang dicatat di log hanya jenis error, dan API mengembalikan 503 dengan pesan umum (host/password tidak bocor).
- Test ke Supabase asli **hanya berjalan** dengan `RUN_SUPABASE_TESTS=1`, supaya test biasa tidak memakai jaringan.

## Kriteria penerimaan
- [x] `/health/db` → `{"status":"ok","pgvector_version":"0.8.2","missing_tables":[]}`.
- [x] Tanpa `DATABASE_URL` → 503 dengan pesan jelas.
- [x] Database tidak bisa dihubungi → 503, password tidak muncul di respons.

## Cara review
Baca `app/db.py` dan `app/routes/health.py`. Buka `http://127.0.0.1:8000/health/db`.
