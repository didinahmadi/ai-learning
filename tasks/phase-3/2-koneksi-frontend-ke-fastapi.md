# 3-2 — Koneksi frontend ke FastAPI

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 3-1
**Ukuran review:** kecil

## Tujuan
Frontend bisa memanggil API dengan cara yang konsisten dan aman.

## Lingkup
- CORS di FastAPI: hanya izinkan `http://localhost:3000` (bisa dikonfigurasi).
- `web/lib/api.ts`: satu klien fetch kecil yang membaca format error `{"detail": {"code", "message"}}`.
- Tipe TypeScript untuk respons API (ditulis manual atau digenerate dari `/openapi.json`).

## Keputusan yang perlu disetujui reviewer
Browser langsung memanggil FastAPI (sederhana, tidak ada secret di browser) vs. lewat proxy di server Next.js. Usulan: **langsung**, karena FastAPI tidak memakai kredensial di sisi browser. Pembatas akses lokal tetap aktif.

## Kriteria penerimaan
- [ ] Asal (origin) lain ditolak oleh CORS.
- [ ] Error API ditampilkan sebagai pesan yang ramah, bukan JSON mentah.
