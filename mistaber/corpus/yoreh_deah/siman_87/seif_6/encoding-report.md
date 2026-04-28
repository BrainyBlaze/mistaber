# Encoding Report — YD 87:6
**Session:** yd_87-6  
**Phase:** hll-encode  
**Date:** 2026-04-28 (revised — Level 4 safek Torah correction; ashk_ah rules)  
**File:** `dsl/corpus/yd_87/seif_6.hll`  
**Build:** ✅ 0 warnings

---

## Rule Summary

### Level 4 — Smoked + Thermal (mechaber / rema / ashk_ah): Safek Torah

| Rule ID | World | Action | Mixture Type | Madrega | Notes |
|---------|-------|--------|--------------|---------|-------|
| `r_smoked_issur_achiila` | mechaber | issur(achiila, d_oraita) | is_smoked_mixture | d_oraita | safek_doraita_patur_malkot annotation |
| `r_smoked_issur_bishul` | mechaber | issur(bishul, d_oraita) | is_smoked_mixture | d_oraita | safek_doraita_patur_malkot |
| `r_smoked_issur_hanaah` | mechaber | issur(hanaah, d_oraita) | is_smoked_mixture | d_oraita | safek_doraita_extends_to_hanaah |
| `r_smoked_issur_achiila_rema` | rema | issur(achiila, d_oraita) | is_smoked_mixture | d_oraita | safek_doraita_patur_malkot |
| `r_smoked_issur_bishul_rema` | rema | issur(bishul, d_oraita) | is_smoked_mixture | d_oraita | |
| `r_smoked_issur_hanaah_rema` | rema | issur(hanaah, d_oraita) | is_smoked_mixture | d_oraita | safek_doraita_extends_to_hanaah |
| `r_smoked_issur_achiila_ashk_ah` | ashk_ah | issur(achiila, d_oraita) | is_smoked_mixture | d_oraita | ArHaSh §87:25; safek_doraita_no_lashes_yeru_nedarim_6 |
| `r_smoked_issur_bishul_ashk_ah` | ashk_ah | issur(bishul, d_oraita) | is_smoked_mixture | d_oraita | |
| `r_smoked_issur_hanaah_ashk_ah` | ashk_ah | issur(hanaah, d_oraita) | is_smoked_mixture | d_oraita | arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6 |
| `r_thermal_issur_achiila` | mechaber | issur(achiila, d_oraita) | is_thermal_water_mixture | d_oraita | safek_doraita_patur_malkot |
| `r_thermal_issur_bishul` | mechaber | issur(bishul, d_oraita) | is_thermal_water_mixture | d_oraita | |
| `r_thermal_issur_hanaah` | mechaber | issur(hanaah, d_oraita) | is_thermal_water_mixture | d_oraita | safek_doraita_extends_to_hanaah |
| `r_thermal_issur_achiila_rema` | rema | issur(achiila, d_oraita) | is_thermal_water_mixture | d_oraita | |
| `r_thermal_issur_bishul_rema` | rema | issur(bishul, d_oraita) | is_thermal_water_mixture | d_oraita | |
| `r_thermal_issur_hanaah_rema` | rema | issur(hanaah, d_oraita) | is_thermal_water_mixture | d_oraita | safek_doraita_extends_to_hanaah |
| `r_thermal_issur_achiila_ashk_ah` | ashk_ah | issur(achiila, d_oraita) | is_thermal_water_mixture | d_oraita | ArHaSh §87:25 |
| `r_thermal_issur_bishul_ashk_ah` | ashk_ah | issur(bishul, d_oraita) | is_thermal_water_mixture | d_oraita | |
| `r_thermal_issur_hanaah_ashk_ah` | ashk_ah | issur(hanaah, d_oraita) | is_thermal_water_mixture | d_oraita | arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6 |

### Level 4 — Blood + Milk (mechaber / rema): D'oraita from issur dam

| Rule ID | World | Action | Mixture Type | Madrega | Notes |
|---------|-------|--------|--------------|---------|-------|
| `r_dam_chalav_issur_achiila` | mechaber | issur(achiila, d_oraita) | is_dam_chalav_mixture | d_oraita | issur_dam_doraita_not_basar_bechalav; Shach §15 machloket annotated |
| `r_dam_chalav_heter_bishul` | mechaber | heter(bishul) | is_dam_chalav_mixture | — | dam ≠ basar; no BB bishul issur |
| `r_dam_chalav_heter_hanaah` | mechaber | heter(hanaah) | is_dam_chalav_mixture | — | blood has no hanaah issur |
| `r_dam_chalav_issur_achiila_rema` | rema | issur(achiila, d_oraita) | is_dam_chalav_mixture | d_oraita | same as mechaber |
| `r_dam_chalav_heter_bishul_rema` | rema | heter(bishul) | is_dam_chalav_mixture | — | |
| `r_dam_chalav_heter_hanaah_rema` | rema | heter(hanaah) | is_dam_chalav_mixture | — | |

### Level 3 — Chalav Meitah + Mei Chalav (mechaber / rema): Derabanan

| Rule ID | World | Action | Mixture Type | Madrega |
|---------|-------|--------|--------------|---------|
| `r_chalav_meitah_issur_achiila` | mechaber | issur(achiila) | is_chalav_meitah_mixture | d_rabanan |
| `r_chalav_meitah_issur_bishul` | mechaber | issur(bishul) | is_chalav_meitah_mixture | d_rabanan |
| `r_chalav_meitah_heter_hanaah` | mechaber | heter(hanaah) | is_chalav_meitah_mixture | — |
| `r_mei_chalav_issur_achiila` | mechaber | issur(achiila) | is_mei_chalav_mixture | d_rabanan |
| `r_mei_chalav_issur_bishul` | mechaber | issur(bishul) | is_mei_chalav_mixture | d_rabanan |
| `r_mei_chalav_heter_hanaah` | mechaber | heter(hanaah) | is_mei_chalav_mixture | — |
| `r_chalav_meitah_issur_achiila_rema` | rema | issur(achiila) | is_chalav_meitah_mixture | d_rabanan |
| `r_chalav_meitah_issur_bishul_rema` | rema | issur(bishul) | is_chalav_meitah_mixture | d_rabanan |
| `r_chalav_meitah_heter_hanaah_rema` | rema | heter(hanaah) | is_chalav_meitah_mixture | — |
| `r_mei_chalav_issur_achiila_rema` | rema | issur(achiila) | is_mei_chalav_mixture | d_rabanan |
| `r_mei_chalav_issur_bishul_rema` | rema | issur(bishul) | is_mei_chalav_mixture | d_rabanan |
| `r_mei_chalav_heter_hanaah_rema` | rema | heter(hanaah) | is_mei_chalav_mixture | — |

### Level 2 — Chalav Zachar Behema (mechaber): Derabanan (inferred)

| Rule ID | World | Action | Mixture Type | Madrega | Notes |
|---------|-------|--------|--------------|---------|-------|
| `r_chalav_zachar_behema_issur_achiila` | mechaber | issur(achiila) | is_chalav_zachar_behema_mixture | d_rabanan | annotation: patur_explicit_derabanan_inferred_maggid_mishneh_shach16 |
| `r_chalav_zachar_behema_issur_bishul` | mechaber | issur(bishul) | is_chalav_zachar_behema_mixture | d_rabanan | same annotation |
| `r_chalav_zachar_behema_heter_hanaah` | mechaber | heter(hanaah) | is_chalav_zachar_behema_mixture | — | |

### Level 1 — Chalav Zachar Adam (rema): Full heter

| Rule ID | World | Action | Mixture Type |
|---------|-------|--------|--------------|
| `r_chalav_zachar_adam_heter_achiila` | rema | heter(achiila) | is_chalav_zachar_adam_mixture |
| `r_chalav_zachar_adam_heter_bishul` | rema | heter(bishul) | is_chalav_zachar_adam_mixture |
| `r_chalav_zachar_adam_heter_hanaah` | rema | heter(hanaah) | is_chalav_zachar_adam_mixture |

### Yesh Omrim — Rema (4 chumrot)

| Rule ID | World | Action | Context | Condition |
|---------|-------|--------|---------|-----------|
| `r_yesh_omrim_stoke_goy_pot` | rema | yesh_omrim_chumra_only | stoke_goy_pot | unconditional |
| `r_yesh_omrim_mix_wash_waters` | rema | yesh_omrim_chumra_only | mix_wash_waters | hot_rinse_condition required (Shach §19) |
| `r_yesh_omrim_head_wash_vessel` | rema | yesh_omrim_chumra_only | head_wash_vessel | unconditional (Shach §20: permits outright) |
| `r_yesh_omrim_winter_oven_pots` | rema | yesh_omrim_chumra_only | winter_oven_pots | unconditional |
| `r_yesh_omrim_bedieved_heter` | rema | bedieved_heter | all 4 contexts | always |

**Total rules:** 46 in 4 worlds (base/mechaber/rema/ashk_ah; gra dispute annotated)

---

## Post-encoding Refinements (2026-04-28)

### Refinement 1: `is_non_qualifying_bishul_method` predicate
Explicit marker for non-qualifying bishul reason. Gra §13 cites Pri Chadash (Yerushalmi Shabbat 7) — smoking may = bishul = assur in Gra world. Annotation renamed: `vadai_doraita_with_lashes_yeru_shabbat_7_pri_chadash` (Gra holds smoking = vadai, not safek).

### Refinement 2: Textual precision — "patur" vs inferred "derabanan" (Level 2, zachar behema)

| Source | Text | Status |
|--------|------|--------|
| SA 87:6 | "פטורין מן המלקות" | explicit patur only |
| Rambam MT 9:6 | "פטור" | explicit patur only |
| Maggid Mishneh on Rambam | implies derabanan remains | inferred |
| Shach §16 | applies to behema sub-type | interpretive |
| Level 3 (meitah/mei_chalav) | "אוסרים המאכל כחלב ממש" (Rema) | **explicitly derabanan** |

Annotation added per-rule: `patur_explicit_derabanan_inferred_maggid_mishneh_shach16`.

### Refinement 3: Level 4 safek Torah re-encoding (major — 2026-04-28)

| Stage | State |
|-------|-------|
| Original | `heter(achiila/bishul)` for smoked/thermal/dam |
| Intermediate | `issur(achiila/bishul, d_rabanan)` + `heter(hanaah)` |
| **Final (correct)** | smoked/thermal: `issur(achiila/bishul/hanaah, d_oraita)` (safek Torah); dam: `issur(achiila, d_oraita)` (issur dam) + `heter(bishul/hanaah)` |

Maggid Mishneh on Rambam 9:6 comment 1 is the decisive source. SA text "ואסורין מדרבנן" applies to mei chalav / meitah / zachar / dam (Maggid Mishneh comment 2 cases), NOT to smoked/thermal.

### Refinement 4: Dam+milk rule structure
`r_dam_chalav_issur_bishul` → `r_dam_chalav_heter_bishul` (renamed + content reversed). Ground: Chullin 113b excludes blood from the gedi derivation → no basar bechalav bishul issur. Blood has no hanaah issur (unlike chelev). Shach §15 machloket (derabanan) encoded as annotation only.

### Refinement 5: ArHaSh §87:25/26 ashk_ah rules
6 new rules (3 smoked + 3 thermal) in ashk_ah world. Preserved for explicit provenance from ArHaSh §87:25 Yerushalmi Nedarim 6 reasoning. Annotation names: `safek_doraita_no_lashes_yeru_nedarim_6` (achiila rules); `arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6` (hanaah rules).

---

## New Vocabulary

### Food Categories Added to `dsl/schema/sorts.hll`

| Value | Hebrew | Normative status |
|-------|--------|-----------------|
| `chalav_zachar_behema` | חלב זכר בהמה | Derabanan (Rambam → Maggid Mishneh → Shach §16) |
| `chalav_zachar_adam` | חלב זכר אדם | Heter — lo mikri chalav (Rema + Gra via Makhshirin 6:5) |
| `chalav_meitah` | חלב מתה | Derabanan (incl. post-shechita, Shach §14) |
| `mei_chalav_thin` | מי חלב דק | Derabanan (NOT nesiuvei dechalba — SA 87:8 boundary) |
| `dam` | דם | Excluded from gedi derivation (Chullin 113b); subcategory(dam, parve) |

### Cooking Methods Added to `dsl/corpus/yd_87/seif_1.hll`

| Value | Hebrew | SA ruling |
|-------|--------|-----------|
| `itan` | עישון | Safek Torah in mechaber/rema/ashk_ah; Gra world: vadai d_oraita (Yerushalmi Shabbat 7 + Pri Chadash) |
| `chamei_tiberya` | חמי טבריה | Safek Torah (Shabbat 40b; Pesachim 41a; no Gra dispute) |

---

## Architecture Notes

### Non-qualifying chalav: isolation from d'oraita rules
Foods with `food_type(F, chalav_zachar_behema/chalav_meitah/...)` do NOT match `mixture_has_chalav(M)` (guarded in base.hll). Therefore `is_beheima_chalav_mixture` = false; no d'oraita rules from `mechaber.hll` activate. Seif 6 rules govern exclusively.

### Smoked/thermal: suppression of seif_1 bishul methods
`cooking_method_of(M, itan/chamei_tiberya)` sets `has_cooking_method(M)=true`, preventing the seif_1 default `is_derech_bishul` from firing. Since `itan`/`chamei_tiberya` are absent from seif_1's `is_not_derech_bishul` list, `bb_derabanan_method(M)=false` too. Seif 6 d_oraita (safek Torah) rules govern.

### Gra world divergence (smoked)
Encoded as `annotation(gra, r_smoked_issur_achiila, vadai_doraita_with_lashes_yeru_shabbat_7_pri_chadash)`. Distinction from mechaber/rema: Gra holds smoking = vadai bishul (lashes applicable), not safek. Full Gra-world override deferred to `dsl/worlds/gra.hll`.

---

## Decision Cross-References

| Decision ID | HLL cross-reference |
|------------|---------------------|
| ED-87-6-001 | `is_smoked_mixture`, `is_dam_chalav_mixture`, `is_thermal_water_mixture`, `is_non_qualifying_bishul_method` |
| ED-87-6-002 | All 7 mixture predicates; `food_category` extensions; `is_chalav_zachar_behema/adam_mixture` split |
| ED-87-6-003 | 4-level normative rule blocks (Levels 1–4); safek Torah d_oraita for smoked/thermal; d_oraita from issur dam |
| ED-87-6-004 | `is_mei_chalav_mixture` boundary comment; `hot_rinse_condition`; `r_yesh_omrim_*` blocks; `@encoding_note ED-87-6-004` |
| ED-87-6-005 | ashk_ah section rules (r_smoked/thermal_issur_*_ashk_ah); `@encoding_note ED-87-6-005` |
