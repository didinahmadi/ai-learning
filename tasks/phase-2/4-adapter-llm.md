# 2-4 — Adapter LLM yang bisa diganti

**Status:** ✅ Selesai
**Bergantung pada:** 2-1, 2-3
**Ukuran review:** kecil

## Tujuan
Kode pembuatan soal tidak bergantung langsung pada satu penyedia LLM.

## Lingkup
- Interface kecil: `generate(system_prompt, user_content, json_schema) -> str`.
- Satu implementasi untuk penyedia terpilih (2-1) + `FakeLLM` untuk test (tanpa jaringan).
- API key di `.env` saja; timeout dan batas token per panggilan.
- Pencatat penggunaan sederhana (jumlah panggilan/token) untuk memantau anggaran.

## Implementasi
- `app/services/llm/base.py` — protocol `LLMClient` + `LLMError`/`BudgetExceededError`.
- `app/services/llm/fake.py` — `FakeLLM` (scripted responses, tanpa jaringan).
- `app/services/llm/gemini.py` — `GeminiLLM`, REST `generateContent` + `responseSchema` untuk JSON terstruktur, timeout dan `max_output_tokens` dikonfigurasi, pesan error tidak pernah menyertakan API key.
- `app/services/llm/usage.py` — `UsageTracker`: ledger JSON lokal per bulan kalender (`api/.llm_usage.json`, di-gitignore), `check_budget()` melempar `BudgetExceededError` begitu estimasi biaya bulan ini ≥ `llm_monthly_budget_usd`.
- `app/config.py` + `.env.example` — `GEMINI_API_KEY` (SecretStr), `GEMINI_MODEL`, `LLM_TIMEOUT_SECONDS`, `LLM_MAX_OUTPUT_TOKENS`, `LLM_MONTHLY_BUDGET_USD` (default 5.0 sesuai 2-1).
- Test: `tests/test_llm_fake.py`, `tests/test_llm_usage.py` (murni `FakeLLM`/`UsageTracker`, tanpa jaringan), `tests/test_llm_gemini.py` (mock `httpx` untuk unit test + satu test opt-in `RUN_LLM_INTEGRATION_TESTS=1` yang memanggil API Gemini asli).

## Catatan
- Budget tracker saat ini per-bulan-kalender saja (sesuai keputusan 2-1: hard stop bulanan, bukan harian); kriteria "batas anggaran harian" di bawah ditafsirkan sebagai batas anggaran bulanan sesuai dokumen keputusan 2-1, karena task 2-1 secara eksplisit menetapkan siklus bulanan, bukan harian.
- Reset bulan berikutnya terjadi otomatis saat `UsageTracker` membaca bulan kalender baru (tidak ada auto-renewal diam-diam terhadap *budget cap*-nya — cap tetap sama sampai diubah manual di `.env`).

## Kriteria penerimaan
- [x] Semua test unit memakai `FakeLLM`; panggilan ke API asli hanya lewat test opt-in.
- [x] API key tidak pernah muncul di log/error.
- [x] Panggilan ditolak bila batas anggaran (bulanan, lihat Catatan) tercapai.
