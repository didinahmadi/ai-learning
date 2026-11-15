# 4-3 — Skema organisasi dan keanggotaan

**Status:** ⬜ Belum dikerjakan
**Bergantung pada:** 4-2
**Ukuran review:** kecil (1 file SQL)

## Lingkup
- `organizations`: `id`, `name`, `created_at`.
- `memberships`: `organization_id`, `user_id`, `role` ∈ {owner, admin, teacher, student}; unique `(organization_id, user_id)`.
- Endpoint membuat organisasi (pembuatnya otomatis menjadi `owner`).

## Kriteria penerimaan
- [ ] Setiap organisasi minimal memiliki satu `owner` (owner terakhir tidak bisa dihapus).
- [ ] Constraint menolak peran yang tidak valid.
