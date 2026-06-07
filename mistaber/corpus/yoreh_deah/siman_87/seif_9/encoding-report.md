# Encoding Report: SA Yoreh De'ah 87:9 — Chalav Keivah

**Session:** yd_87-9  
**Date:** 2026-06-04  
**Phase:** hll-encode  
**Build:** `python -m mistaber.dsl.build` — 0 warnings  
**Tests:** 22/22 passed  

---

## Rules Generated

| Rule ID | World | Type | Madrega | Description |
|---------|-------|------|---------|-------------|
| `r_keivah_mechaber_heter_bishul` | mechaber | heter | — | Mechaber: mutar to cook meat with any keivah milk |
| `r_keivah_mechaber_heter_achiila` | mechaber | heter | — | Mechaber: mutar to eat meat with any keivah milk |
| `r_keivah_mechaber_heter_hanaah` | mechaber | heter | — | Mechaber: mutar to benefit from any keivah milk mixture |
| `r_rema_keivah_karush_heter` | rema | heter | — | Rema: karush keivah milk = mutar (not chalav) |
| `r_rema_keivah_tzalul_issur_bishul` | rema | issur | d_oraita | Rema: tzalul keivah milk + beheima = issur bishul d'oraita |
| `r_rema_keivah_tzalul_issur_achiila` | rema | issur | d_oraita | Rema: tzalul keivah milk + beheima = issur achiila d'oraita |
| `r_rema_keivah_tzalul_issur_hanaah` | rema | issur | d_oraita | Rema: tzalul keivah milk + beheima = issur hanaah d'oraita (HAL-2, added at review) |

**Total: 7 rules** (3 Mechaber heter + 1 Rema karush heter + 3 Rema tzalul issur)

---

## New Predicates & Types

| Name | Type | Description |
|------|------|-------------|
| `chalav_keivah` | food_category | Base type — milk found in abomasum |
| `chalav_keivah_karush` | food_category | Congealed keivah milk (mutar per all) |
| `chalav_keivah_tzalul` | food_category | Liquid keivah milk (Rema: issur d'oraita) |
| `mixture_has_chalav_keivah/1` | derived predicate | Mixture contains any chalav_keivah |
| `is_chalav_keivah_mixture/1` | derived predicate | Beheima + any chalav_keivah |
| `is_chalav_keivah_karush_mixture/1` | derived predicate | Beheima + congealed keivah milk |
| `is_chalav_keivah_tzalul_mixture/1` | derived predicate | Beheima + liquid keivah milk |

**Schema change:** `chalav_keivah`, `chalav_keivah_karush`, `chalav_keivah_tzalul` added to `food_category` enum in `dsl/schema/sorts.hll`.

---

## Files Modified

| File | Change |
|------|--------|
| `dsl/corpus/yd_87/seif_9.hll` | **New** — complete encoding |
| `dsl/corpus/yd_87/base.hll` | Guard extension (ED-87-9-003) |
| `dsl/schema/sorts.hll` | 3 new values in `food_category` enum |

---

## Encoding Architecture

The encoding follows the **nasiyovei pattern** established in seif_8:

1. New food categories are declared outside the `mixture_has_chalav` guard → Mechaber heter fires "naturally" (no competing issur from general BB rules)
2. Mechaber world asserts explicit `heter(...)` facts for the entire `is_chalav_keivah_mixture` predicate (covers all states)
3. Rema world has fine-grained rules: explicit `heter(...)` for `is_chalav_keivah_karush_mixture`, explicit `issur(... d_oraita)` for `is_chalav_keivah_tzalul_mixture`
4. `dispute()` structural facts record the machloket at two levels:
   - `dispute(mechaber, rema, chalav_keivah_tzalul_status)` — primary
   - `dispute(rabbenu_tam, rashi, chalav_keivah_karush_status)` — secondary

---

## Decision Traceability Matrix

| Decision ID | Type | Choice | HLL Rules / Predicates Affected |
|-------------|------|--------|---------------------------------|
| ED-87-9-001 | event_identification | is_chalav_keivah_mixture | `mixture_has_chalav_keivah/1`, `is_chalav_keivah_mixture/1`, all 7 rule blocks |
| ED-87-9-002 | feature_selection | karush + tzalul subtypes | `chalav_keivah_karush`, `chalav_keivah_tzalul`, `is_chalav_keivah_karush_mixture/1`, `is_chalav_keivah_tzalul_mixture/1` |
| ED-87-9-003 | category_assignment | isolated from mixture_has_chalav | `base.hll` guard (3 new `not food_type` clauses), `subcategory/2` facts |
| ED-87-9-004 | boundary_case | Mechaber + Rema only; Rashi/Maharshal annotation | `annotation(rema, r_rema_keivah_karush_heter, maharshal_...)`, `dispute(rabbenu_tam, rashi, ...)` |

---

## Annotation Facts

| Annotation | Meaning |
|------------|---------|
| `kaf_hachayim_sk75_sefardim_machmir_tzalul_bedieved` | Even Sefardim should be stringent for tzalul bedieved |
| `rabbenu_tam_tzalul_chalav_mamash_issur_doraita` | Rema's tzalul rule follows Rabbenu Tam |
| `shach_sk25_tzalul_assur_afilu_bedieved` | Shach confirms assur even bedieved for tzalul |
| `tzalul_she_nikrash_din_tzalul_rashba_shach_sk25` | Tzalul that congealed retains tzalul status |
| `maharshal_ys_25_107_karush_assur_minority_not_adopted_lhalacha` | Maharshal's stricter view not adopted |

---

## Test Coverage

22 tests in `.mistaber-artifacts/tests/test_yd_87_9.py`:

- **7 detection tests** — all mixture predicates fire correctly; guard confirmed (no `mixture_has_chalav`, no `is_beheima_chalav_mixture` for keivah milk)
- **6 Mechaber tests** — heter for tzalul, karush, unspecified; no issur
- **4 Rema tests** — issur d'oraita for tzalul; heter for karush; no issur for karush
- **5 machloket tests** — Mechaber ≠ Rema on tzalul; both agree on karush; regular chalav regression; scenario file tests

All 22 passed in 89.71s.
