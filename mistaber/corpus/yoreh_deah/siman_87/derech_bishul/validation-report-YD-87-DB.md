# Validation Report: YD 87 — Derech Bishul

## Summary
- **Reference:** YD 87 — Derech Bishul (דרך בישול)
- **Validated:** 2026-03-25
- **Status:** PASSED

## Compilation
- HLL Compilation: **passed** (29 .hll files, 0 errors, 2 warnings)
- Warnings: 2x "Using negation on OWA predicate 'holds'" — intentional for gap detection
- ASP Grounding: **passed** (61ms)
- Satisfiability: **SAT** (718 atoms with standard scenario)
- Note: policy.lp requires config_policy injection (pre-existing, not our issue)

## Semantic Validation

### B1: Grounding — PASSED
Program grounds without errors. 61ms.

### B2: Satisfiability — PASSED (SAT)
718 shown atoms with standard beheima+chalav scenario.

### B3: World Inheritance — PASSED
`derech_bishul_class(bishul_al_ha_esh, vadai_ken)` inherited by all 7 worlds:
base, mechaber, rema, gra, ashk_ah, ashk_mb, sefardi_yo.
No missing worlds.

### B4: Makor Chain Integrity — PASSED
57 rules, 78 makor atoms. No rules missing makor.

### B5: Vocabulary Completeness — PASSED
0 undeclared predicate warnings. All 16 new predicates have @declare.
3 new sorts, 3 new enums registered in schema/sorts.hll.
base.yaml updated by build pipeline.

### B6: Decision Completeness — PASSED
- Decision types: 4/4 present (event_identification, feature_selection, category_assignment, boundary_case)
- Total decisions: 4 (3 definitive, 1 probable)
- @encoding_note cross-references: 4 unique ED-IDs, all valid
- No invalid references

## Behavioral Tests — 18/18 PASSED

| Test Class | Tests | Status |
|-----------|-------|--------|
| TestDerechBishulPositive | 6 | PASSED |
| TestDerechBishulNegative | 3 | PASSED |
| TestDerechBishulSafek | 4 | PASSED |
| TestFactualSafek | 1 | PASSED |
| TestRashbaInterpretation | 3 | PASSED |
| TestBlockedLimud | 1 | PASSED |

### Key test results:
- **Positive:** bishul_al_ha_esh → d_oraita (achiila, bishul, hanaah) + d_rabanan (bekhol inyan)
- **Negative:** tzonein → only d_rabanan, NO d_oraita
- **Safek textual:** meusshan → safek_issur(achiila, m, d_oraita, textual)
- **Safek factual:** unknown_cooking_method → safek_issur(achiila, m, d_oraita, factual)
- **Rashba:** kli_sheni = vadai_lo classified; no override on d_rabanan (agrees with bekhol inyan)
- **Limiter:** blocked_limud(from(bb), to(taamo_ke_ikaro), ...) present

## Query Verification — ALL PASSED

| Query | Expected | Result |
|-------|----------|--------|
| E1: esh → mechaber d_oraita | asserts(mechaber, issur(achiila, m1, d_oraita)) | PASS |
| E2: tzonein → no mechaber d_oraita | NOT asserts(mechaber, issur(achiila, m2, d_oraita)) | PASS |
| E2b: tzonein → mechaber d_rabanan | asserts(mechaber, issur(achiila, m2, d_rabanan)) | PASS |
| E3: meusshan → safek textual | asserts(mechaber, safek_issur(achiila, m3, d_oraita, textual)) | PASS |
| E4: unknown → safek factual | asserts(mechaber, safek_issur(achiila, m4, d_oraita, factual)) | PASS |
| E5: Rashba kli_sheni | asserts(shita_rashba, derech_bishul_class(kli_sheni, vadai_lo)) | PASS |
| E6: blocked limud | blocked_limud(from(bb), to(taamo_ke_ikaro), reason(...)) | PASS |
| E7: cross-world | mechaber d_oraita + rema holds d_oraita | PASS |

## Performance
- Average query time: **69ms** (10 runs) — well under 100ms threshold

## Issues Found
None. All checks passed.

## Notes
- metugan removed from base during review (no direct BB makor — Yerushalmi be'aya is about nedarim only)
- Rashba override on d_rabanan removed during review (Rashba agrees with bekhol inyan, ta'am is rationale not restriction)
- chamei_tverya confidence noted as lower (through Maggid Mishneh, not direct makor)
- safek_issur is a marker only — connection to safek engine (policy_route → din_status) is scope for future session
