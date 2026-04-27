# Encoding Report: SA YD 87:4 — Chalav Isha and Tamei Mixtures (Mara'it Ayin)

**Session:** yd_87-4
**Siman:** 87 | **Seif:** 4
**Phase:** hll-encode
**Date:** 2026-04-23

---

## Rules Encoded

| Rule ID | Authority | Action | Madrega | Mechanism |
|---------|-----------|--------|---------|-----------|
| `r_isha_bishul` | mechaber | `issur(bishul, M, d_rabanan)` | d_rabanan | mara'it ayin |
| `r_isha_bitul` | mechaber | `bitul(M, mashehu)` | d_rabanan | mara'it ayin |
| `r_isha_bitul_peri_toar` | peri_toar | `bitul(M, mashehu)` | d_rabanan | endorses mashehu |
| `r_isha_bitul_levush` | levush | `bitul(M, rov)` | d_rabanan | requires rov |
| `r_tamei_rema_beheima` | rema | `issur(bishul, M, d_rabanan)` | d_rabanan | kal vachomer |
| `r_of_rema_marit_exempt` | rema | `heter(bishul, M)` | d_rabanan | of excluded from scope |

**Total:** 6 rules across 4 `@rule` blocks in `seif_4.hll`

---

## Interpretation Blocks

| File | Commentator | Rule Affected | Action |
|------|-------------|---------------|--------|
| `taz.hll` | Taz | `r_tamei_rema_beheima` | `removes_condition(taz, r_tamei_rema_beheima, marit_ayin_applies)` |
| `shach.hll` | Shach | `r_of_rema_marit_exempt` | `removes_condition(shach, r_of_rema_marit_exempt, of_exempt_from_marit_ayin)` |

---

## New Schema Elements

| Element | Type | File |
|---------|------|------|
| `chalav_isha` | `@enum food_category` value | `dsl/schema/sorts.hll` |
| `issur_reason_type` | `@enum` | `dsl/schema/sorts.hll` |
| `issur_reason/2` | `@declare` predicate | `dsl/schema/sorts.hll` |
| `rule_bitul_shiur/2` | `@declare` predicate | `dsl/schema/sorts.hll` |
| `bitul/2` | `@declare` predicate | `dsl/schema/sorts.hll` |
| `is_isha_chalav_mixture/1` | `@declare` derived predicate | `dsl/corpus/yd_87/base.hll` |
| `mixture_has_chalav_isha/1` | `@declare` derived predicate | `dsl/corpus/yd_87/base.hll` |
| `machloket_internal_option/3` | `@declare` predicate | `dsl/vocabulary/base.yaml` |

---

## New Worlds

| World | Parents | Purpose |
|-------|---------|---------|
| `peri_toar` | `mechaber` | Explicitly endorses mashehu bitul for chalav isha |
| `levush` | `rema` | Requires rov bitul — disputes Peri Toar |

**Extended:** `ashk_ah` now inherits `levush`; gains `machloket_internal_option/3` facts for both Ashkenazi positions.

---

## Build Result

```
python -m mistaber.dsl.build
[OK] 28 .hll files compiled
[OK] base.yaml updated — 8 new entries
[OK] meta.lp regenerated
[OK] No errors
```

---

## Compilation Artifacts

| Source (DSL) | Generated (Ontology) |
|---|---|
| `dsl/corpus/yd_87/seif_4.hll` | `ontology/corpus/yd_87/seif_4.lp` |
| `dsl/corpus/yd_87/base.hll` | `ontology/corpus/yd_87/base.lp` |
| `dsl/interpretations/taz.hll` | `ontology/interpretations/taz.lp` |
| `dsl/interpretations/shach.hll` | `ontology/interpretations/shach.lp` |
| `dsl/worlds/levush.hll` | `ontology/worlds/levush.lp` |
| `dsl/worlds/peri_toar.hll` | `ontology/worlds/peri_toar.lp` |
| `dsl/worlds/ashk_ah.hll` | `ontology/worlds/ashk_ah.lp` |
| `dsl/schema/sorts.hll` | `ontology/schema/sorts.lp` |

---

## Encoding Decisions Cross-Referenced

| Decision | Type | HLL Location |
|----------|------|-------------|
| ED-87-4-001 | event_identification | `seif_4.hll` — two-block structure |
| ED-87-4-002 | feature_selection | `sorts.hll` + `base.hll` |
| ED-87-4-003 | category_assignment | `sorts.hll` + `seif_4.hll` |
| ED-87-4-004 | boundary_case | `taz.hll` + `shach.hll` |
| ED-87-4-005 | boundary_case | `seif_4.hll` + `levush.hll` + `peri_toar.hll` + `ashk_ah.hll` |
