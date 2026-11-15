# 4-8 — Skema dan manajemen kelas

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-5
**Ukuran review:** kecil

## Lingkup
- `classes`: `id`, `organization_id`, `name`.
- `class_members`: `class_id`, `user_id`; unique.
- `quiz_assignments`: kuis mana yang diberikan ke kelas mana.
- Endpoint CRUD kelas (admin/owner) dan memberikan kuis ke kelas (teacher).
- `participant_name` di `quiz_attempts` diganti `user_id`.

## Kriteria penerimaan
- [ ] Siswa hanya melihat kuis yang diberikan ke kelasnya.
- [ ] Siswa tidak bisa mengerjakan kuis kelas lain.
