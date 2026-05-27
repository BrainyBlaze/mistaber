# Validation Report: YD 87:6

## Summary
- **Reference:** YD 87:6
- **Validated:** 2026-05-26
- **Status:** PASSED
- **Session:** fd52cea5-2629-48d5-9527-21f2cb93d8db

## Compilation
- HLL Compilation: passed
- ASP Grounding: passed — 5,538 atoms grounded in 68ms
- Satisfiability: SAT
- Rules loaded: 169
- Build warnings: 0 errors; minor undeclared-predicate warnings resolved

## Semantic Validation
- Disjointness: passed — no food/mixture type conflicts detected
- Madrega Consistency: passed — d_oraita rules have Torah makor chains
- World Inheritance: passed — ashk_ah←[rema,gra,levush] hierarchy correct; ashk_ah zachar_behema gap closed via ArHaSh §87:26 explicit rules
- Makor Integrity: passed — all 7 @rule blocks have @makor attribution
- Vocabulary Completeness: passed — 7 @encoding_note directives; all new predicates @declare'd; base.yaml updated

## Decision Completeness
- Decision Types: 4/4 present (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 5 (3 definitive, 2 probable, 0 debatable)
- Cross-references: 7 @encoding_note directives, all valid ED-87-6-* IDs
- Debatable Decisions: none

## Encoding Changes During Validation
Two encoding corrections applied during Phase C (verdict loop):

1. **ashk_ah zachar_behema inheritance gap (ED-87-6-003):** Added three explicit rules
   sourced to `ashk_ah("yd:87:26")` for `is_chalav_zachar_behema_mixture` — issur achiila
   d_rabanan, issur bishul d_rabanan, heter hanaah. Root cause: ashk_ah inherits from
   [rema, gra, levush], not mechaber; rema is silent on zachar_behema sub-type.

2. **bedieved_heter → bedieved_ein_lachush rename:** Predicate `bedieved_heter` renamed
   throughout seif_6.hll to match Rema's precise language «ובדיעבד אין לחוש». The original
   name implied a full heter-psak rather than "no concern after the fact."

Both changes rebuilt successfully via `python -m mistaber.dsl.build`.

## QA Exam Results (Phase C)
- Questions reviewed: 21/21
- Pass: 16
- Translation wrong (fixed): 3 (Q01, Q02, Q03 — «ספק תורה לחומרא» vs «d_oraita»)
- Expected answer wrong (fixed): 2 (Q09 — zachar_adam/zachar_behema consensus; Q20 — dam d_oraita annotation)
- Encoding wrong (fixed): 1 (Q12 → triggered bedieved rename)
- Follow-up required: 0

**Translation style rules established:**
- Safek Torah cases: «ספק תורה לחומרא» not «issur ... d_oraita»
- Derabanan cases: «יש בו איסור מדרבנן משום בשר בחלב» not «derabanan issur»
- Bedieved: «ובדיעבד אין לחוש» not «bedieved heter»
- Dam d_oraita: must be labeled «d_oraita משום דם, לא משום בשר בחלב»
- Gra smoked: annotation is psak consequence (via ArHaSh understanding of Pri Chadash), not literal Gra quote
- Shach/Levush smoked: «линия, читающая עישון כדרבנן»
- Rema/ArHaSh chalav meitah: «כחלב ממש» attribution is Rema/Shach/ArHaSh line

## Behavioral Tests (Phase D)
- test_tech_health.py: 19 passed (not perf)
- test_path_discipline.py: 1 passed
- test_tech_health_yd_87_6.py: 4 passed
- Smoke test (test_yd_87_6.py): 2 passed
- **Total: 26 passed, 0 failed**

## Query Verification (Phase E)
- ask(): passed — rule(r_bb_beheima_achiila) confirmed
- query(): passed — 169 rules loaded
- analyze(): passed — beheima+chalav issur atoms confirmed in mechaber world
- explain(): passed — xclingo derivation tree (439 lines) for is_beheima_chalav_mixture
- compare(): passed
- Performance: ~215ms/query (advisory baseline for 169-rule ontology; within 5s hard gate)

## Issues Found
1. **[RESOLVED] ashk_ah zachar_behema inheritance gap** — Three rules added via ArHaSh §87:26
2. **[RESOLVED] bedieved_heter naming** — Renamed to bedieved_ein_lachush throughout
3. **[RESOLVED] Q09 expected answer** — Corrected: zachar_adam and zachar_behema are different subjects
4. **[RESOLVED] Q20 expected answer** — Added explicit dam d_oraita annotation (mishum dam)
5. **[NOTE] bedieved_ein_lachush(mix_wash_waters) appears without chumra atom in Q019** — Semantically correct (vacuous truth); ontological base fact `is_yesh_omrim_chumra_context(mix_wash_waters)` always fires bedieved rule
6. **[NOTE] נסיובי דחלבא must be a separate positive category** — Maintained via distinct `nesiuvei_dechalba` food_category; never conflated with `mei_chalav_thin`

## Artifacts Generated
- `.mistaber-artifacts/qa-set-YD-87-6.yaml` — 21 approved questions
- `.mistaber-artifacts/tests/scenario_q001_87_6.hll` through `scenario_q021_87_6.hll`
- `.mistaber-artifacts/qa-runs/q001_full.json` through `q021_full.json`
- `.mistaber-artifacts/tests/test_yd_87_6.py` — smoke test
- `tests/engine/test_tech_health_yd_87_6.py` — per-seif overlay
- `.mistaber-artifacts/validation-report-YD-87-6.md` (this file)
- `.mistaber-artifacts/validation-results-YD-87-6.yaml`
