---
phase: validate
passed: true
reference: "YD 87:7"
validated_at: "2026-05-28T10:00:00+00:00"
---

# Validation Report: YD 87:7 — Shlil and Exempt Animal Parts

## Summary
- **Reference:** YD 87:7
- **Validated:** 2026-05-28
- **Status:** PASSED

## Compilation
- HLL Compilation: passed
- ASP Grounding: passed
- Satisfiability: SAT

## Semantic Validation
- Disjointness: passed
- Madrega Consistency: passed
- World Inheritance: passed
- Makor Integrity: passed

## Vocabulary Completeness
- Build warnings: 0
- New predicates declared: 14 (@declare directives in seif_7.hll)
- @encoding_note directives: 6 (ED-87-7-001 through ED-87-7-006, with sub-IDs)
- base.yaml updated: verified

## Decision Completeness
- Decision Types: 4/4 present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 8 (4 definitive, 2 probable, 2 debatable)
- Cross-references: 8 @encoding_note directives, all valid
- Debatable Decisions Flagged: ED-87-7-004b (special skins safek), ED-87-7-004c (hollow bone safek)

## QA-Set Exam (Phase A0/C)
- Total questions: 15 (approved by RNekhoda 2026-05-28)
- Verdicts:
  - pass: 15/15
  - encoding_wrong resolved: 1 (Q015 — heter+issur conflict for special skins)
  - translation_wrong resolved: 1 (Q009 — rema mechanics clarified)
- Encoding fix applied: `not is_special_skin_chalav_mixture(M)` guard added to 3 heter hanaah rules
- All 15 scenarios: xclingo traces confirmed (metadata_source=xclingo_output)

## Behavioral Tests
- Positive Tests: 4 passed (Q001, Q007, Q011, Q012)
- Negative Tests: 3 passed (Q002, Q003, Q010)
- Machloket Tests: 3 passed (Q004, Q006, Q009)
- Safek Tests: 3 passed (Q005, Q006, Q015)
- Boundary Tests: 4 passed (Q008, Q013, Q014, Q015)

## Tech Health (Phase D)
- test_tech_health.py (19 tests, not perf): 19 passed
- test_path_discipline.py: 1 passed
- test_tech_health_yd_87_7.py (4 tests): 4 passed
- Smoke test (test_yd_87_7.py, 2 tests): 2 passed

## Query Verification (Phase E)
- query(): passed (11 worlds, correct food_part_type ontology scope)
- compare(): passed (mechaber/rema cross-world)
- Average query time: 239ms (< 500ms threshold)

## Issues Found
1. Q015 encoding fix: `r_non_basar_part_heter_hanaah` (mechaber/rema/ashk_ah) asserted
   `heter(hanaah)` simultaneously with `issur(hanaah,d_oraita)` for special skins.
   Fix: added `not is_special_skin_chalav_mixture(M)` guard. Rebuild confirmed clean.
2. Q009 translation: clarified that Rema has an independent parallel rule, not inheritance.
   No encoding change needed.

## Artifacts
- qa-set-YD-87-7.yaml: 15 questions, approved 2026-05-28
- qa-run-YD-87-7.yaml: 15 run entries with atoms + traces
- qa-translation-YD-87-7.yaml: 15 natural language translations
- qa-review-YD-87-7.yaml: all 15 pass verdicts
- tests/scenario_q001_87_7.hll through scenario_q015_87_7.hll
- tests/test_yd_87_7.py (smoke test)
- qa-runs/q001_full.json through q015_full.json
- qa-runs/q001_atoms.json through q015_atoms.json
- qa-runs/q001_traces.txt through q015_traces.txt
