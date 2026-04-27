---
phase: hll-encode
siman: 87
seif: 4
passed: true
timestamp: 2026-04-23T09:00:00Z
---

# Validation Report — hll-encode — YD 87:4

## Result: PASSED (6/6)

### Checklist

| # | Check | Status | Detail |
|---|-------|--------|--------|
| 1 | New `.hll` file exists | ✅ PASS | `dsl/corpus/yd_87/seif_4.hll` |
| 2 | `@world`/`@rule`/`@makor`/`@madrega` present | ✅ PASS | 4 `@rule` blocks, all with `@makor` + `@madrega` |
| 3 | Every new predicate has `@declare` | ✅ PASS | `issur_reason/2`, `rule_bitul_shiur/2`, `bitul/2`, `is_isha_chalav_mixture/1`, `mixture_has_chalav_isha/1` — all declared |
| 4 | `dsl build` succeeds | ✅ PASS | `python -m mistaber.dsl.build` — 28 files, 0 errors |
| 5 | Decision cross-refs in `@encoding_note` | ✅ PASS | ED-87-4-001…005 all referenced |
| 6 | ≥5 notes logged | ✅ PASS | 7 notes logged |

### Compiled Artifacts

| Source | Generated | Size |
|--------|-----------|------|
| `seif_4.hll` | `ontology/corpus/yd_87/seif_4.lp` | 82 lines |
| `taz.hll` | `ontology/interpretations/taz.lp` | 11 lines |
| `shach.hll` | `ontology/interpretations/shach.lp` | 11 lines |
| `levush.hll` | `ontology/worlds/levush.lp` | 14 lines |
| `peri_toar.hll` | `ontology/worlds/peri_toar.lp` | 14 lines |
| `ashk_ah.hll` | `ontology/worlds/ashk_ah.lp` | updated |
