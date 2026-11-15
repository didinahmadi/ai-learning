# 1-9 — Upload ulang yang aman (idempotensi)

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 1-8
**Ukuran review:** kecil

## Tujuan
Mengunggah file yang sama dua kali, atau mencoba lagi setelah gagal, tidak boleh menggandakan chunk.

## Aturan (berdasarkan SHA-256)
| Status buku yang sudah ada | Perilaku |
|---|---|
| `ready` | Kembalikan buku yang sudah ada, tanpa proses ulang (`duplicate: true`). |
| `failed` | Proses ulang memakai `book_id` yang sama; chunk lama diganti. |
| `processing` | Tolak dengan 409 ("sedang diproses"). |

## Di luar lingkup
Penguncian untuk banyak pengguna bersamaan (POC hanya satu pengguna). Constraint `unique (sha256)` tetap menjadi pengaman terakhir.

## Kriteria penerimaan
- [ ] Upload yang sama dua kali → 1 record buku, jumlah chunk tidak berubah.
- [ ] Gagal lalu coba lagi → chunk tidak ganda, status menjadi `ready`.
- [ ] Insert dengan SHA yang sama secara bersamaan ditangani (UniqueViolation → kembalikan buku yang sudah ada).

## Keputusan yang perlu disetujui reviewer
Buku yang tertinggal di status `processing` (misalnya server mati di tengah proses) akan terus ditolak. Untuk POC: tambahkan pengecekan sederhana: jika `updated_at` > 15 menit lalu, anggap gagal dan proses ulang.
