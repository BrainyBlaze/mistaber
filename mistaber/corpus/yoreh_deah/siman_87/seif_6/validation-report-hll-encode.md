# Validation Report — YD 87:6 (hll-encode)
**Session:** yd_87-6  
**Phase:** hll-encode  
**Date:** 2026-04-28 (revised — Level 4 safek Torah correction; ashk_ah rules; annotation cleanup)  
**passed:** true

---

## Test Results

| Suite | Tests | Passed | Failed |
|-------|-------|--------|--------|
| `test_yd_87_6.py` | 44 | **44** | 0 |
| Full regression (`tests/`) | 732 | **732** | 0 |

**Build:** `python -m mistaber.dsl.build` → 0 warnings, 37 .hll files compiled.  
**Ruff:** `ruff check + ruff format --check test_yd_87_6.py` → All clean.

---

## Test Coverage

### Level 4 — Safek Torah: smoked / thermal water (mechaber + rema)
*Final encoding 2026-04-28: Maggid Mishneh on Rambam 9:6 comment 1 — beit d'lo ifshita Yerushalmi Nedarim 6 → safek Torah. d_oraita level; patur min hamelakot; hanaah also assur.*

| Test | Result |
|------|--------|
| `test_smoked_mixture_detected` | ✅ `is_smoked_mixture` fires for itan method |
| `test_smoked_doraita_achiila_mechaber` | ✅ mechaber asserts `issur(achiila, d_oraita)` — safek Torah |
| `test_smoked_issur_hanaah_mechaber` | ✅ mechaber asserts `issur(hanaah, d_oraita)` + no `asserts(mechaber, heter(hanaah))` |
| `test_smoked_doraita_patur_malkot_mechaber` | ✅ d_oraita fires + `safek_doraita_patur_malkot` annotation present |
| `test_smoked_is_non_qualifying_bishul` | ✅ `is_non_qualifying_bishul_method` marker fires |
| `test_smoked_doraita_achiila_rema` | ✅ rema asserts `issur(achiila, d_oraita)` + `issur(hanaah, d_oraita)` |
| `test_thermal_mixture_detected` | ✅ `is_thermal_water_mixture` fires |
| `test_thermal_doraita_mechaber` | ✅ `issur(achiila/hanaah, d_oraita)` + no heter achiila |
| `test_thermal_is_non_qualifying_bishul` | ✅ marker fires |
| `test_thermal_doraita_achiila_rema` | ✅ rema asserts `issur(achiila, d_oraita)` |

### Level 4 — Blood+milk: d'oraita from issur dam (mechaber + rema)
*Dam ≠ basar in gedi derivation (Chullin 113b). D'oraita issur achiila from issur dam (not basar bechalav). No basar bechalav bishul issur. Hanaah mutar. Shach §15 machloket annotated.*

| Test | Result |
|------|--------|
| `test_dam_chalav_detected` | ✅ `is_dam_chalav_mixture` fires |
| `test_dam_chalav_doraita_mechaber` | ✅ `issur(achiila, d_oraita)` + `heter(hanaah)` + `asserts(mechaber, heter(bishul))` |
| `test_dam_chalav_doraita_achiila_rema` | ✅ rema: `issur(achiila, d_oraita)` + `heter(hanaah)` |
| `test_dam_no_beheima_chalav` | ✅ blood ≠ beheima → no `is_beheima_chalav_mixture` |

### Level 4 — ASHK_AH world (Arukh HaShulchan §87:25 — safek Torah)
*Consistent with mechaber/rema (both also safek Torah per Maggid Mishneh). Preserved for explicit provenance: ArHaSh §87:25 reasons from Yerushalmi Nedarim 6:1, rejects Shach/Levush and Pri Chadash.*

| Test | Result |
|------|--------|
| `test_smoked_doraita_ashk_ah` | ✅ `issur(achiila, d_oraita)` in ashk_ah |
| `test_smoked_hanaah_assur_ashk_ah` | ✅ `issur(hanaah, d_oraita)` in ashk_ah; no `asserts(ashk_ah, heter(hanaah))` |
| `test_smoked_bishul_issur_ashk_ah` | ✅ `issur(bishul, d_oraita)` in ashk_ah — safek Torah covers all three prohibitions |
| `test_thermal_doraita_ashk_ah` | ✅ `issur(achiila, d_oraita)` in ashk_ah |
| `test_thermal_hanaah_assur_ashk_ah` | ✅ `issur(hanaah, d_oraita)` in ashk_ah |

### Level 3 — Derabanan (chalav meitah + mei chalav)
| Test | Result |
|------|--------|
| `test_chalav_meitah_detected` | ✅ `is_chalav_meitah_mixture` fires |
| `test_chalav_meitah_derabanan_achiila_mechaber` | ✅ `issur(achiila, d_rabanan)` |
| `test_chalav_meitah_no_doraita` | ✅ no `holds(issur(d_oraita), mechaber)` |
| `test_chalav_meitah_heter_hanaah_mechaber` | ✅ `heter(hanaah)` |
| `test_chalav_meitah_derabanan_rema` | ✅ rema also asserts `issur(d_rabanan)` |
| `test_mei_chalav_detected` | ✅ |
| `test_mei_chalav_derabanan_mechaber` | ✅ |
| `test_mei_chalav_heter_hanaah` | ✅ |
| `test_mei_chalav_derabanan_rema` | ✅ |

### Level 2 — Derabanan (chalav zachar behema)
| Test | Result |
|------|--------|
| `test_chalav_zachar_behema_detected` | ✅ |
| `test_chalav_zachar_behema_derabanan_mechaber` | ✅ `issur(achiila, d_rabanan)` |
| `test_chalav_zachar_behema_no_doraita` | ✅ mechaber world: no d'oraita |
| `test_chalav_zachar_behema_heter_hanaah` | ✅ `heter(hanaah)` |

### Level 1 — Full heter (chalav zachar adam, Rema)
| Test | Result |
|------|--------|
| `test_chalav_zachar_adam_detected` | ✅ `is_chalav_zachar_adam_mixture` fires |
| `test_chalav_zachar_adam_heter_rema` | ✅ rema asserts `heter(achiila/bishul/hanaah)` |
| `test_chalav_zachar_adam_no_issur` | ✅ no issur of any kind in rema world |

### Yesh omrim (4 Rema chumrot)
| Test | Result |
|------|--------|
| `test_yesh_omrim_stoke_goy_pot` | ✅ unconditional |
| `test_yesh_omrim_winter_oven_pots` | ✅ unconditional |
| `test_yesh_omrim_head_wash_vessel` | ✅ unconditional |
| `test_yesh_omrim_mix_wash_waters_with_hot_rinse` | ✅ fires WITH hot_rinse_condition |
| `test_yesh_omrim_mix_wash_waters_without_hot_rinse` | ✅ does NOT fire without hot_rinse |
| `test_yesh_omrim_bedieved_heter_all_contexts` | ✅ all 4 contexts have `bedieved_heter` |

### Boundary conditions
| Test | Result |
|------|--------|
| `test_standard_beheima_chalav_still_doraita` | ✅ standard mixture still d'oraita assur |
| `test_standard_beheima_chalav_not_non_qualifying` | ✅ standard not marked non-qualifying |
| `test_non_qualifying_chalav_types_no_beheima_chalav_mixture` | ✅ chalav_meitah does not trigger d'oraita |

---

## Engine Analysis (Direct Python API)

```
smoked/mechaber:   asserts(mechaber, issur(achiila/bishul/hanaah, m1, d_oraita)) ✓
                   annotation: safek_doraita_patur_malkot_yeru_nedarim_6
                   GRA: annotation vadai_doraita_with_lashes_yeru_shabbat_7_pri_chadash
smoked/ashk_ah:    asserts(ashk_ah, issur(achiila/bishul/hanaah, m1, d_oraita)) ✓
                   annotation: arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6
thermal/mechaber:  asserts(mechaber, issur(achiila/bishul/hanaah, m2, d_oraita)) ✓
                   annotation: safek_doraita_patur_malkot_yeru_nedarim_6
thermal/ashk_ah:   asserts(ashk_ah, issur(achiila/bishul/hanaah, m2, d_oraita)) ✓
dam/mechaber:      asserts(mechaber, issur(achiila, m3, d_oraita)) ✓
                   asserts(mechaber, heter(bishul, m3)) ✓
                   asserts(mechaber, heter(hanaah, m3)) ✓
                   annotation: issur_dam_doraita_not_basar_bechalav
                   annotation(shach): machloket_shach_says_derabanan_yd87_15
meitah/mechaber:   asserts(mechaber, issur(achiila/bishul, mme, d_rabanan)) ✓
                   asserts(mechaber, heter(hanaah, mme)) ✓
                   asserts(rema, same) ✓
zachar_b/mechaber: asserts(mechaber, issur(achiila/bishul, mzb, d_rabanan)) ✓
                   annotation: patur_explicit_derabanan_inferred_maggid_mishneh_shach16
zachar_a/rema:     asserts(rema, heter(achiila/bishul/hanaah, mza)) ✓
                   mechaber silent (correct — lo mikri chalav klal)
```

**Machloket check** (`asserts(W, heter(achiila, M))`): "No disputes found" — correct. ashk_ah/mechaber/rema all hold issur for smoked/thermal; zachar_adam heter is rema-only (not a machloket — mechaber is simply silent).

---

## Architecture Fixes Applied

### Fix 1: `subcategory(dam, parve)`
Blood lacks top-level basar/chalav/parve classification. Added to seif_6.hll. Schema constraint satisfied.

### Fix 2: `mixture_has_chalav` guards (base.hll)
Four guards added (chalav_zachar_behema/adam, chalav_meitah, mei_chalav_thin) following the seif_4 chalav_isha pattern. Prevents subcategory(X, chalav) propagation from triggering d'oraita is_beheima_chalav_mixture for non-qualifying types.

### Fix 3: Test precision for negative assertions
Negative d'oraita tests use `holds(issur(...), mechaber)` not any-atom substring. GRA legitimately endorses d_oraita for smoked via annotation.

### Fix 4: Level 4 — Safek Torah (Maggid Mishneh on Rambam 9:6)
Original encoding was `heter(achiila/bishul)` → first corrected to `issur(d_rabanan)` → final correct encoding: `issur(achiila/bishul/hanaah, d_oraita)` with `safek_doraita_patur_malkot_yeru_nedarim_6` annotation. Maggid Mishneh is the decisive source showing smoked+thermal = safek Torah (not derabanan). Hanaah also assur (safek Torah extends fully).

### Fix 5: Dam+milk rule structure
`r_dam_chalav_issur_bishul` → `r_dam_chalav_heter_bishul` (RENAMED + reversed). Dam ≠ basar in gedi derivation → no basar bechalav bishul issur. Hanaah rule unchanged (heter). Shach §15 machloket annotated.

### Fix 6: Annotation cleanup
`annotation(..., key_distinction_hanaah_assur_unlike_mechaber_rema)` → `annotation(..., arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6)`. Previous name was factually wrong: mechaber/rema also assert hanaah issur (safek Torah extends to hanaah). ArHaSh rules preserved for provenance, not for practical divergence.

---

## Scenarios

| File | Status |
|------|--------|
| `scenario_pos_87_6.hll` | All 7 mixture types + yesh omrim hot_rinse + safek Torah markers |
| `scenario_neg_87_6.hll` | Boundary: smoked = d_oraita (not derabanan); zachar_adam no issur; dam ≠ beheima_chalav |

---

## Compile Results

```
Build: python -m mistaber.dsl.build
[1/4] Found 37 .hll files + 1 .lp passthrough(s)
[2/4] Registry: 47 sorts, 334 predicates, 111 enum values, 11 worlds, 2 interpretations
[3/4] Compiled 37 files
[4/4] Generated meta.lp
Build complete. 0 warnings.
```
