# Validation Report — YD 87:6 (validate phase)
**Session:** yd_87-6  
**Phase:** validate  
**Date:** 2026-04-28  
**passed:** true

---

## DoD Checklist (validate phase)

| Check | Status | Detail |
|-------|--------|--------|
| scenario_pos_87_6.hll exists | ✅ | `.mistaber-artifacts/tests/scenario_pos_87_6.hll` |
| scenario_neg_87_6.hll exists | ✅ | `.mistaber-artifacts/tests/scenario_neg_87_6.hll` |
| test_yd_87_6.py exists | ✅ | `.mistaber-artifacts/tests/test_yd_87_6.py` |
| All tests pass | ✅ | 44/44 passed |
| Full regression suite | ✅ | 732/732 passed — no regressions |
| engine_analyze confirms claims | ✅ | Direct Python API: all 4 levels produce correct holds/asserts atoms |
| engine_machloket confirms | ✅ | `asserts(W, heter(achiila, M))` → "No disputes found" (correct) |
| ≥4 session notes | ✅ | 10+ notes added across validate + corpus-prep phases |
| test_results in metadata | ✅ | Included in checkpoint call |
| compile_results in metadata | ✅ | Included in checkpoint call |

---

## Findings Summary

**F1 (resolved): `subcategory(dam, parve)` required**
Blood lacks a top-level food classification. Added to seif_6.hll. Schema constraint satisfied.

**F2 (resolved): `mixture_has_chalav` guards for seif_6 types**
The seif_6 non-qualifying chalav types (zachar_behema/adam, meitah, mei_chalav_thin) have
`subcategory(X, chalav)` for taxonomy. Without guards, `food_type` propagation would trigger
`is_beheima_chalav_mixture` → d'oraita. Added 4 guards in base.hll (same pattern as chalav_isha).

**F3 (resolved): Test precision for negative d'oraita checks**
GRA world endorses `issur(d_oraita)` for smoked mixtures (as expected — annotation). Negative
tests now check `holds(issur(...), mechaber)` specifically, not any-atom substring.

**F4 (resolved): Level 4 fundamental re-encoding — safek Torah (not derabanan)**
Original encoding (derabanan for smoked/thermal/dam) was incorrect. Maggid Mishneh on Rambam 9:6
comment 1 explicitly: "המעושן בעיא דלא איפשיטא בירושלמי בנדרים — וידוע שספק תורה להחמיר ואין לוקין עליו.
והמבושל בחמי טבריא — שהוה שוה למעושן." — smoked + thermal = safek Torah, not derabanan.
Shach §13 states patur-aval-assur for the OTHER cases (mei chalav/meitah/zachar/dam), not for
smoked/thermal. SA 87:6 text "ואסורין מדרבנן" was incorrectly read as covering all cases.
Corrected: mechaber + rema: issur(achiila/bishul/hanaah, M, d_oraita) with
annotation(safek_doraita_patur_malkot_yeru_nedarim_6). Hanaah also assur (safek extends to all uses).
Dam+milk: d'oraita achiila from issur DAM (not basar bechalav — Chullin 113b: blood ≠ basar);
heter(bishul) added; heter(hanaah) unchanged (dam has no hanaah issur). Shach §15 machloket
on dam annotated (derabanan per Shach — not the mechaber ruling). 44/44 tests pass.

**F5 (resolved): ashk_ah world — Arukh HaShulchan §87:25 safek Torah position**
ArHaSh holds smoked+thermal = safek Torah per Yerushalmi Nedarim 6:1. Rejects Shach §13/Levush
("ואינו כן") and Pri Chadash (d'oraita with lashes). Consistent with mechaber/rema (both also
safek Torah per Maggid Mishneh on Rambam 9:6). ashk_ah rules encoded for explicit provenance:
(1) ArHaSh §87:25 Yerushalmi Nedarim 6 makor; (2) explicit rejection of Shach/Levush+Pri Chadash;
(3) ashk_ah world scope. Patur min hamelakot preserved via annotation. 6 new rules added.
Test precision: `asserts(ashk_ah, heter(hanaah, M))` world-specific check (not bare substring).

---

## Test Results

```
pytest .mistaber-artifacts/tests/test_yd_87_6.py -v
44 passed in 5.29s

pytest tests/ --tb=short -q
732 passed in 230.71s
```

## Compile Results

```
python -m mistaber.dsl.build
[1/4] Found 37 .hll files + 1 .lp passthrough(s)
[2/4] Registry: 47 sorts, 334 predicates, 111 enum values, 11 worlds, 2 interpretations
[3/4] Compiled 37 files
[4/4] Generated meta.lp
Build complete. 0 warnings.
```
