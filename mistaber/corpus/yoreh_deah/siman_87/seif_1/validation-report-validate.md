---
phase: validate
passed: true
validated_at: "2026-05-10T00:00:00Z"
validator: "validate-skill-self-check"
items:
  - key: qa_set_yaml_exists
    passed: true
    detail: ".mistaber-artifacts/qa-set-YD-87-1.yaml present, 10 questions approved by RNekhoda"
  - key: qa_set_user_completeness_attestation
    passed: true
    detail: "coverage_intent.user_completeness_attestation non-empty, attested_by: RNekhoda"
  - key: qa_set_topics_covered_non_empty
    passed: true
    detail: "8 topics covered in coverage_intent.topics_covered"
  - key: qa_set_decisions_covered_referenced
    passed: true
    detail: "ED-87-1-001 through ED-87-1-004 all referenced"
  - key: per_question_scenario_files_exist
    passed: true
    detail: "10 scenario_q{NNN}_87_1.hll files in .mistaber-artifacts/tests/"
  - key: qa_run_yaml_exists
    passed: true
    detail: ".mistaber-artifacts/qa-run-YD-87-1.yaml present with entries for all 10 questions"
  - key: qa_run_traces_populated
    passed: true
    detail: "All runs have non-empty traces (2-5 per run), metadata_source=xclingo_output"
  - key: qa_run_xclingo_failure_acknowledged
    passed: true
    detail: "No xclingo_failure flags; all traces populated"
  - key: qa_run_sidecars_exist
    passed: true
    detail: "30 sidecar files: q001-q010 each have _atoms.json and _traces.txt"
  - key: qa_translation_yaml_exists
    passed: true
    detail: ".mistaber-artifacts/qa-translation-YD-87-1.yaml with 10 entries"
  - key: qa_review_yaml_exists
    passed: true
    detail: ".mistaber-artifacts/qa-review-YD-87-1.yaml with 10 verdicts"
  - key: qa_review_no_blocking
    passed: true
    detail: "10/10 pass, 0 follow_up_required"
  - key: tech_health_pytest_passes
    passed: true
    detail: "19/19 passed (not perf)"
  - key: per_seif_tech_overlay_passes
    passed: true
    detail: "4/4 passed: test_tech_health_yd_87_1.py"
  - key: pytest_does_not_touch_artifacts
    passed: true
    detail: "1/1 passed: test_path_discipline.py"
  - key: cli_hll_native_works
    passed: true
    detail: "mistaber analyze .hll --world mechaber returns valid JSON with atoms and traces"
  - key: compilation_passed
    passed: true
    detail: "38 .hll compiled, 0 warnings, SAT"
  - key: semantic_checks_passed
    passed: true
    detail: "Disjointness 0 violations, madrega 43 rules, vocabulary 0 warnings"
  - key: encoding_fix_applied
    passed: true
    detail: "r_bb_beheima_sheria_hanaah removed; r_bb_derabanan_hanaah_mutar added per Shach sk2"
findings_summary: >-
  All validate-stage self-DoD items passed. QA workflow produced 10 user-approved
  questions with 10/10 pass verdicts. One encoding bug found and fixed: false
  issur(hanaah,d_rabanan) in base world removed; both Mechaber and Rema now
  correctly hold heter(hanaah) for non-d'oraita b'b per Shach sk2. Tech-health
  suite 24/24 passed. No blocking user verdicts remain.
---

# Validation Report — validate (self-attested) — YD 87:1

## Commands Run
- `python -m mistaber.dsl.build` — 38 files compiled, SAT
- `mistaber analyze` × 10 scenarios — all via canonical native-HLL CLI
- `pytest tests/engine/test_tech_health.py -m "not perf"` — 19/19
- `pytest tests/engine/test_path_discipline.py` — 1/1
- `pytest tests/engine/test_tech_health_yd_87_1.py` — 4/4
- `pytest .mistaber-artifacts/tests/test_yd_87_1.py` — 1/1

## Artifacts Produced
- `qa-set-YD-87-1.yaml` — 10 questions (approved + attested)
- `qa-runs/q001-q010_full.json` + `_atoms.json` + `_traces.txt` — 30 sidecar files
- `qa-translation-YD-87-1.yaml` — 10 translations
- `qa-review-YD-87-1.yaml` — 10 verdicts (all pass)
- `validation-report-YD-87-1.md` — full validation report
- `tests/scenario_q001-q010_87_1.hll` — 10 scenario files
- `tests/test_yd_87_1.py` — smoke test
- `tests/engine/test_tech_health_yd_87_1.py` — per-seif overlay

## Encoding Fix
Removed `r_bb_beheima_sheria_hanaah` (false `issur(hanaah,d_rabanan)` in base world).
Added `r_bb_derabanan_hanaah_mutar` per Shach sk2. Discovered during Q-87-1-004 review.

## Non-Blocking Observations
- GRA endorses d'oraita for kavush — potential GRA encoding issue, out of scope seif 1.
