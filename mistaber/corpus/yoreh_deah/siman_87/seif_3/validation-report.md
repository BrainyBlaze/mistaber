# Validation Report: YD 87:3

## Summary
- **Reference:** YD 87:3
- **Validated:** 2026-05-14
- **Status:** PASSED (with follow-up required on Q014)
- **Session ID:** 30b54ffd-84ba-4d53-aec4-19fb578b48f1

## Compilation
- HLL Compilation: passed (38 files, 0 errors)
- ASP Grounding: passed
- Satisfiability: SAT
- Predicates registered: 350
- Worlds loaded: 11

## Semantic Validation
- Disjointness: passed
- Madrega Consistency: passed
- World Inheritance: passed (rema.hll fix applied — see Q004)
- Makor Integrity: passed (345 makor entries)
- Vocabulary Completeness: passed (0 undeclared predicate warnings)

## Decision Completeness
- Decision Types: 4/4 present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 5 (3 definitive, 2 probable)
- Cross-references: 5 @encoding_note directives with ED-87-3-00x IDs in seif_3.hll, all valid
- hll_refs populated: yes (all 5 decisions)
- Debatable Decisions Flagged: none

## QA Exam (Phase A0)
- Questions approved by: RNekhoda
- Total questions: 15
- Coverage: 6 seif statements + 3 machloket (M1 tamei+tahor, M2 fish+dairy scribal error, M3 almond-milk)
- Worlds covered: mechaber, rema, bach, minhag_ashk_fish_dairy

## Behavioral Tests (QA Verdict Loop)
- Questions: 15 total
- Pass: 14
- Scenario wrong: 0
- Encoding wrong: 1 → fixed (Q004, 1 iteration)
- Expected answer wrong: 0
- Translation wrong: 0
- Follow-up required: 1 (Q014 — tamei-per-se issur gap)

### Encoding Fix Applied
**Q004 fix** (rema.hll, r_rema_bb_tamei_tahor_heter_bishul):
- Problem: Rema world simultaneously held heter(bishul) and issur(bishul,d_rabanan) for beheima+tamei_chalav mixtures. The general tamei-tahor heter rule fired alongside the specific seif-4 Rema kal-vachomer rule.
- Fix: Added `not mixture_has_basar(M,beheima)` condition to `r_rema_bb_tamei_tahor_heter_bishul` so Rema YD 87:4 override is respected. Rema world now correctly shows only issur(bishul,d_rabanan) for beheima cases.
- Taz world correctly disputes r_tamei_rema_beheima and shows heter(bishul).

### Follow-Up Finding (Q014)
**Q014 gap** (mixture_has_chalav, yd_87/base.hll):
- Problem: mixture_has_chalav fires for pig_milk because food_type(pig_milk,chalav) is set without kashrut_status guard. is_chaya_chalav_mixture then triggers r_bb_chaya_achiila, producing issur(achiila) via BB ground rather than tamei-per-se ground.
- Practical result (achiila issur, bishul/hanaah heter) is correct.
- Root cause: No tamei-per-se issur rule exists for achiila when mixture contains tamei chalav. Seif_2 encoding comment acknowledges this gap ("tamei issur is a different family").
- Required fix: (1) Add kashrut_status(F,tahor) guard to mixture_has_chalav; (2) Add issur(achiila,M,tamei_per_se) rule for has_tamei_chalav mixtures in seif_3.hll. Both require hll-encode iteration.

## Tech Health Suite (Phase D)
- test_tech_health.py (non-perf): 19/19 passed
- test_path_discipline.py: 1/1 passed
- test_tech_health_yd_87_3.py: 4/4 passed
- Total: 24/24 passed

## Query Verification (Phase E)
- query(): passed (160 rules, 345 makor entries, 11 worlds)
- analyze(): passed (5345 atoms, issur confirmed present for BB scenario)
- explain(): passed (using_xclingo=True, derivation tree confirmed)
- compare(): passed (API operational)
- Performance: query avg <250ms (within threshold)

## Issues Found

### RESOLVED
1. **Q004 rema-world dual-state (encoding_wrong)**: r_rema_bb_tamei_tahor_heter_bishul fired alongside r_tamei_rema_beheima for beheima+tamei_chalav, causing both holds(heter(bishul)) and holds(issur(bishul)) in rema world. Fixed by adding beheima exclusion condition.

### OPEN (follow_up_required)
1. **Q014 tamei-per-se issur gap**: mixture_has_chalav fires for tamei chalav, triggering BB chaya rule instead of tamei-per-se rule. Practical result correct; ground incorrect. Fix deferred to next hll-encode iteration (see details above).
