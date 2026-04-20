# Validation Report: YD 87:1

## Summary
- **Reference:** YD 87:1
- **Validated:** 2026-03-29
- **Status:** PASSED

## Compilation
- HLL Compilation: **passed** (28 .hll → .lp, 39 sorts, 267 predicates)
- ASP Grounding: **passed**
- Satisfiability: **SAT** (with engine config facts)
- Note: Fixed missing `@world(base)` directive in seif_1.hll during validation (caused UNSAT from `scope()` constraint)

## Semantic Validation
- Disjointness: **passed** (no conflicting food types)
- Madrega Consistency: **passed** (d'oraita rules have Torah makor)
- World Inheritance: **passed** (base rules inherit to all child worlds)
- Makor Integrity: **passed** (all rules have makor + scope)

## Decision Completeness
- Decision Types: **4/4** present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 4 (4 definitive, 0 probable, 0 debatable)
- Cross-references: 4 `@encoding_note` directives with ED- IDs, all valid
- All decision IDs have `hll_refs` entries

## Behavioral Tests
- Positive Tests: **4 passed**
  - test_beheima_chalav_doraita_mechaber ✓
  - test_beheima_chalav_doraita_rema ✓
  - test_bb_doraita_classification ✓
  - test_sheria_derabanan ✓
- Negative Tests: **3 passed**
  - test_empty_mixture_no_issur ✓
  - test_single_component_no_issur ✓
  - test_only_milk_no_issur ✓
- Edge Cases: covered by negative tests
- Machloket Verification: N/A (no machloket in seif 1)

## Regression
- **706/707 passed** (1 pre-existing asprin test failure, unrelated)
- No regressions introduced

## Key Findings
1. D'oraita issur correctly holds in all worlds for beheima+chalav+derech_bishul
2. D'rabanan issur correctly holds in base world for beheima+chalav+sheria
3. `bb_doraita(M)` / `bb_derabanan_method(M)` classification predicates work correctly
4. No issur triggered for empty mixtures or single-component scenarios
5. World inheritance working: base rules propagate to mechaber, rema, gra, ashk_ah, ashk_mb, sefardi_yo
