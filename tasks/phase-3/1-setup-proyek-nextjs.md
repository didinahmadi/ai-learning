# 3-1 — Setup proyek Next.js minimal

**Status:** ⬜ Belum dikerjakan (menunggu Phase 2 selesai)
**Bergantung pada:** Phase 2 selesai
**Ukuran review:** kecil

## Tujuan
Kerangka frontend dengan Next.js + React + Tailwind CSS. FastAPI tetap menjadi satu-satunya backend.

## Lingkup
- Folder `web/` dengan Next.js (App Router), TypeScript, Tailwind.
- Tata letak dasar: navigasi ke 3 layar (Buku, Bank Soal, Kuis).
- `web/.env.example` hanya berisi `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`.

## Di luar lingkup
Design system, library komponen besar, login, dashboard.

## Kriteria penerimaan
- [ ] `npm run dev` berjalan di `localhost:3000`.
- [ ] `npm run build` dan `npm run lint` lolos.
- [ ] Tidak ada secret (database URL, API key LLM) di kode atau env frontend.
