# Validation Report: YD 87:1

## Summary
- **Reference:** YD 87:1
- **Validated:** 2026-05-10
- **Status:** PASSED
- **Encoding Fix Applied:** Yes (issur hanaah d'rabanan in base world — removed)

## Compilation
- HLL Compilation: **passed** (38 .hll → .lp, 49 sorts, 350 predicates)
- ASP Grounding: **passed** (5109 atoms)
- Satisfiability: **SAT**

## Semantic Validation
- Disjointness: **passed** (0 violations)
- Madrega Consistency: **passed** (43 d'oraita rules present)
- World Inheritance: **passed**
- Makor Integrity: **passed**
- Vocabulary: **passed** (0 undeclared predicate warnings)

## Decision Completeness
- Decision Types: **4/4** present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 4 (4 definitive, 0 probable, 0 debatable)
- Cross-references: 4 `@encoding_note` directives with ED-87-1-xxx IDs
- All decision IDs have `hll_refs` entries

## QA Workflow (Phase C)
- Questions: **10 total** (approved by RNekhoda)
- Categories: positive(3), boundary(3), negative(1), cross-world(1), safek(1), default(1)
- Verdicts: **10/10 pass**, 0 scenario_wrong, 0 encoding_wrong, 0 follow_up_required
- Encoding bug discovered and fixed: `r_bb_beheima_sheria_hanaah` removed

## Tech Health Suite (Phase D)
- `test_tech_health.py`: **19/19 passed**
- `test_path_discipline.py`: **1/1 passed**
- `test_tech_health_yd_87_1.py`: **4/4 passed**
- Smoke test (`test_yd_87_1.py`): **1/1 passed**

## Encoding Fix
**Issue:** `asserts(base, issur(hanaah, M, d_rabanan)) :- bb_derabanan_method(M)` created
false prohibition — mechaber world inherited issur hanaah for non-d'oraita sheria/maliach/kavush cases.

**Fix:** Rule `r_bb_beheima_sheria_hanaah` removed. New rule `r_bb_derabanan_hanaah_mutar`
added asserting `heter(hanaah)` in both mechaber and rema worlds.

**Source:** Shach sk2 (YD 87:1:2) explicitly states non-d'oraita b'b is mutar b'hanaah,
citing Mechaber seif 3, Tur, Rambam, Sefer HaChinuch. Not a machloket — consensus position.

## Non-Blocking Observations
- GRA world: `holds(issur(achiila,m1,d_oraita),gra)` for kavush scenario — GRA endorses
  d'oraita for all beheima+chalav regardless of method. Separate GRA encoding review recommended.

## Key Findings
1. D'oraita triple prohibition correctly holds in mechaber and rema for beheima+chalav+derech_bishul ✓
2. D'rabanan bishul+achiila correctly holds for sheria/maliach/kavush; hanaah mutar ✓
3. Default CWA: no cooking method → derech bishul → d'oraita ✓
4. Single-component scenario produces no issur ✓
5. Cross-world: mechaber and rema fully agree on d'oraita level ✓
6. Encoding bug fixed: false machloket on hanaah for d'rabanan cases eliminated ✓
