---
phase: validate
reference: "YD 87:2"
validated_at: "2026-05-12T21:30:00+00:00"
passed: true
---

# Validation Report: YD 87:2

## Summary
- **Reference:** YD 87:2
- **Validated:** 2026-05-12T21:30:00+00:00
- **Status:** PASSED
- **Session:** 35a28240-c7f5-44d8-8341-cb67d610c518

## Compilation
- HLL Compilation: passed (38 files, 350 predicates, 49 sorts, 126 enum values)
- ASP Grounding: passed
- Satisfiability: SAT
- Build warnings: 0 errors, 0 critical warnings

## Encoding Defect Resolved
**encoding_wrong** identified and fixed during Phase C QA verdict loop:
- **File:** `mistaber/dsl/interpretations/shach.hll` (lines 41-43, removed)
- **Defect:** Orphan rule `asserts(shach, issur(bishul, M, d_rabanan))` incorrectly attributed a bishul prohibition to the Shach world. Shach is a commentator, not a Kripke world (`world(shach)` absent). Rule had no `@rule`/`@makor` block and contradicted Shach YD 87:3 sk 3 which explicitly permits bishul.
- **Fix:** Deleted the rule. Shach/Rema dispute on mara'it ayin scope is correctly encoded via `removes_condition(shach, r_of_rema_marit_exempt, of_exempt_from_marit_ayin)` + `dispute(shach, rema, of_beheima_marit_ayin_scope)` metadata atoms — the proper interpretation-layer mechanism.
- **Post-fix DSL build:** SAT, 38 files, 350 predicates.

## Semantic Validation
- Disjointness: passed (no food_type contradictions)
- Madrega Consistency: passed (seif_2 intentionally has no madrega atoms per ED-87-2-003; d_oraita inherited from 87:1)
- World Inheritance: passed (seif_2 atoms are global ground facts, not world-scoped)
- Makor Integrity: passed (9 scope_expansion_source atoms cover full Torah→SA provenance chain)
- Vocabulary Completeness: passed (all new predicates have @declare, @sort, @enum directives; 0 build warnings)

## Decision Completeness
- Decision Types: 4/4 present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 4 (4 definitive, 0 probable, 0 debatable)
- Cross-references: 4 @encoding_note directives in seif_2.hll, all referencing valid ED-87-2-xxx IDs
- Debatable Decisions Flagged: none

## Phase C: QA Exam (13 Questions)

| Q# | Topic | Verdict |
|----|-------|---------|
| Q001 | Beef+milk → d'oraita BB | pass |
| Q002 | Lamb+milk → d'oraita BB | pass |
| Q003 | Beef+goat_milk (cross-species, s2 parity) | pass |
| Q004 | 87:2 metadata vs new asserts() | pass |
| Q005 | Deer+milk → excluded (chaya category) | pass |
| Q006 | Chicken+milk → excluded (of, d'rabanan only) | pass (after encoding_wrong fix) |
| Q007 | Fish+milk → excluded from 87:2 scope | pass |
| Q008 | Hermeneutic principle dibber_hakatuv_bahoveh | pass |
| Q009 | 9 scope_expansion_source atoms complete | pass |
| Q010 | No machloket on 87:2 (mechaber=rema) | pass |
| Q011 | Category sufficiency (no species info needed) | pass |
| Q012 | Tamei milk → outside d'oraita BB scope | pass (empty atoms expected) |
| Q013 | Mother-relation irrelevance | pass |

**QA Result: 13/13 pass**

## Phase D: Tech Health Suite
- `test_tech_health.py -m "not perf"`: 19/19 passed (52.4s)
- `test_path_discipline.py`: 1/1 passed (0.05s)
- `test_tech_health_yd_87_2.py` (per-seif overlay): 11/11 passed (0.07s)
- Smoke test `test_yd_87_2.py`: 1/1 passed (20.7s)

**Tech Health Result: 32/32 passed**

## Phase E: Query Verification
- `ask()`: 4/4 seif_2 atoms confirmed (is_beheima_species, chalav_source_unrestricted, bb_d_oraita_basar_scope, hermeneutic_principle_applied)
- `query()`: is_beheima_species={cow,sheep,goat}; scope_expansion_sources=9; bb_d_oraita_excludes={chaya,of,dag}
- `explain()`: xclingo active, 346 tree entries for is_beheima_chalav_mixture derivation
- `compare()`: correctly returns [] for global non-world-scoped seif_2 atoms (expected)
- Average query time: 217ms

## Performance
- Average Query Time: 217ms (acceptable for ASP solver)
- Grounding Time: ~1s (full ontology load)
- Build Time: 52.4s (full tech health suite)

## Issues Found and Resolved
1. ~~**FIXED** — encoding_wrong in shach.hll: orphan `asserts(shach, issur(bishul, M, d_rabanan))` rule removed~~
2. ~~**FIXED** — `@show(asserts/2)` leakage in Q001/Q002 scenarios showing unrelated seif_6 background atoms~~
3. ~~**FIXED** — Q003 translation precision: "milk source doesn't matter" → "mother/source restriction doesn't matter" to avoid implying tamei milk is OK~~

## Artifacts Generated
- `.mistaber-artifacts/qa-set-YD-87-2.yaml` — 13-question QA exam (user-approved)
- `.mistaber-artifacts/qa-run-YD-87-2.yaml` — CLI run records
- `.mistaber-artifacts/qa-translation-YD-87-2.yaml` — engine-to-natural translations
- `.mistaber-artifacts/qa-review-YD-87-2.yaml` — verdicts
- `.mistaber-artifacts/tests/scenario_q{001-013}_87_2.hll` — 13 scenario files
- `.mistaber-artifacts/tests/test_yd_87_2.py` — smoke test
- `tests/engine/test_tech_health_yd_87_2.py` — per-seif tech health overlay (11 tests)
- `mistaber/dsl/interpretations/shach.hll` — encoding_wrong fixed (lines 41-43 removed)
