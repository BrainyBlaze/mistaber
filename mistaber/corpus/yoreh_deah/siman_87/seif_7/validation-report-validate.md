---
phase: validate
session_id: e9c4ac26-a927-42ce-99fb-8309377ab13e
generated_at: "2026-06-02T00:00:00Z"
validator_version: 1
passed: true
items:
  - key: scenario_pos_file_exists
    required: true
    passed: true
    detail: ".mistaber-artifacts/tests/scenario_pos_87_7.hll confirmed present"

  - key: scenario_neg_file_exists
    required: true
    passed: true
    detail: ".mistaber-artifacts/tests/scenario_neg_87_7.hll confirmed present"

  - key: pytest_file_exists
    required: true
    passed: true
    detail: ".mistaber-artifacts/tests/test_yd_87_7.py confirmed present (2 smoke tests)"

  - key: pytest_passes
    required: true
    passed: true
    detail: "2 passed in 86.34s — test_yd_87_7_smoke_analyze_hll PASSED, test_yd_87_7_smoke_traces_present PASSED. Exit code 0."

  - key: scenario_analyze_ok
    required: true
    passed: true
    detail: >
      scenario_pos_87_7.hll (mechaber world): 76 atoms returned, metadata_source=xclingo_output.
      is_beheima_chalav_mixture(m_pos) derived; holds(issur(achiila,m_pos,d_oraita),mechaber)
      asserted; is_shlil atom confirmed.
      scenario_neg_87_7.hll (mechaber world): 73 atoms returned, metadata_source=xclingo_output.
      asserts(mechaber,issur(achiila,m_neg,d_rabanan)) present; asserts(mechaber,heter(hanaah,m_neg))
      present; is_beheima_chalav_mixture NOT fired (correct for non_basar_behema_part).
      Both scenarios executed without error via CLI direct invocation.

  - key: machloket_test_coverage
    required: true
    passed: true
    detail: >
      Two machloket claims in the encoding: (1) ben_pekua d'oraita in ashk_ah world
      (r_ben_pekua_doraita_ashk_ah + annotation/3 recording opposing view); (2) hollow bone
      marrow safek — Minchat Yaakov (machmir) vs Belei Yosef (meikel) via annotation predicates.
      engine_machloket returns no cross-world asserts conflicts — correct, because these disputes
      are encoded as annotation/3 predicates per corpus convention (not as conflicting asserts/2
      across worlds, which would create an architectural inconsistency).
      QA scenarios Q004 (ben_pekua) and Q005/Q006 (hollow bone marrow) cover both claims.

  - key: min_notes_4
    required: true
    passed: true
    detail: "7 validate-phase notes logged (minimum 4 required)"

  - key: test_results_in_metadata
    required: true
    passed: true
    detail: >
      validate checkpoint test_results present: smoke_tests={passed:2,failed:0},
      tech_health={passed:19,failed:0}, path_discipline={passed:1,failed:0},
      tech_health_seif={passed:4,failed:0}, qa_exam={total:15,pass:15}

  - key: compile_results_in_metadata
    required: true
    passed: true
    detail: >
      validate checkpoint compile_results present: hll_compilation=passed, grounding=passed,
      satisfiability=SAT, build_warnings=0

  - key: encoding_notes_cross_reference_decisions
    required: true
    passed: true
    detail: >
      9 @encoding_note directives in seif_7.hll. All 8 ED IDs (ED-87-7-001, 002, 003, 004a, 004b,
      004c, 005, 006) present in both @encoding_note references and encoding-decisions-YD-87-7.yaml.
      No dangling references; no orphaned YAML decisions.

findings_summary: |
  10/10 items passed; no blockers.
  Scenario analysis confirmed correct normative derivations: shlil d'oraita (pos), shilya d'rabanan+heter_hanaah (neg).
  2 pytest smoke tests pass; 15/15 QA scenarios pass; test_results and compile_results in checkpoint.
  Machloket claims covered via annotation/3 pattern. 7 validate notes. All required artifact files present.
---

# Validation Report: phase=validate, YD 87:7 — Shlil and Exempt Animal Parts

**Session:** e9c4ac26-a927-42ce-99fb-8309377ab13e
**Generated:** 2026-06-02
**Result:** PASSED — 10/10 items passed

---

## Context

Encoding of Shulchan Aruch Yoreh Deah 87:7 (shlil/fetal tissue d'oraita; exempt animal parts
d'rabanan). The source `.hll` file at `mistaber/dsl/corpus/yd_87/seif_7.hll` encodes 8 encoding
decisions across all 4 required types. The compiled artifact `mistaber/ontology/corpus/yd_87/seif_7.lp`
is current (mtime 1779954331 > seif_7.hll mtime 1779953952). Prior phases corpus-prep and hll-encode
are both approved by RNekhoda.

This is a re-validation following artifact relocation (files copied to canonical `.mistaber-artifacts/`
dotted-prefix location) and checkpoint update (test_results + compile_results populated).

---

## Per-Item Findings

### Scenario Files and Pytest

All three required test files are present in `.mistaber-artifacts/tests/`:
- `scenario_pos_87_7.hll` — shlil (fetal tissue) + milk, positive d'oraita case
- `scenario_neg_87_7.hll` — shilya (placenta) + milk, negative (d'rabanan only) case
- `test_yd_87_7.py` — 2 smoke tests exercising `MistaberEngine.analyze_hll()`

Pytest exit code 0. Both smoke tests pass in 86s (xclingo path).

### Scenario Analysis Results

**Positive scenario** (shlil + milk, mechaber world): 76 atoms, including:
- `is_beheima_chalav_mixture(m_pos)` — mixture detection fired correctly
- `is_shlil(m_pos)` — provenance marker derived (food_part_type shlil → is_shlil)
- `holds(issur(achiila,m_pos,d_oraita),mechaber)` — d'oraita prohibition confirmed
- mechaber, rema, and ashk_mb worlds all assert d'oraita issur for all three actions

**Negative scenario** (shilya + milk, mechaber world): 73 atoms, including:
- `asserts(mechaber,issur(achiila,m_neg,d_rabanan))` — d'rabanan issur only
- `asserts(mechaber,heter(hanaah,m_neg))` — heter hanaah present (Rema 87:1 pattern)
- `is_beheima_chalav_mixture` NOT in atom list (correct — shilya is non_basar_behema_part)

Both scenarios returned `metadata_source=xclingo_output` confirming derivation traces active.

### Machloket Coverage

The encoding contains two disputed-authority claims:

1. **Ben pekua** (AH §28 / Nodeh BiYehuda Tinyana §36): `r_ben_pekua_doraita_ashk_ah` asserts
   d'oraita in ashk_ah world. `annotation(ashk_ah, r_ben_pekua_doraita_ashk_ah, machloket_opposing_view_...)`
   records the opposing view (like chalav shchuta, exempt). QA Q004 covers this.

2. **Hollow bone marrow safek** (M"Y machmir vs Bl"Y meikel): `r_marrow_safek_issur_achiila` encodes
   the machmir position with `annotation(belei_yosef, r_marrow_safek_issur_achiila, meikel_...)` for
   the meikel view. QA Q005/Q006 cover this.

These are encoded as `annotation/3` predicates, not conflicting `asserts/2` across worlds. The
`engine_machloket` tool (which checks for cross-world `asserts` conflicts) correctly returns no
disputes — annotation-level machloket is the correct architectural pattern for this corpus, consistent
with all prior YD 87 seifim.

### Encoding Decision Cross-References

9 `@encoding_note` directives in `seif_7.hll` referencing IDs: ED-87-7-001, 002, 003, 004a, 004b,
004c, 005, 006. All 8 IDs confirmed present in `encoding-decisions-YD-87-7.yaml` with all 4 required
decision types: `event_identification` (001), `feature_selection` (002, 005), `category_assignment`
(003), `boundary_case` (004a, 004b, 004c, 006).

### Checkpoint Metadata

`test_results` populated: 2 smoke tests pass, 19 tech health, 4 seif-specific health, 15/15 QA exam.
`compile_results` populated: hll_compilation=passed, satisfiability=SAT, build_warnings=0.

---

## Recommended Next Steps

All items passed. The validate checkpoint is at `pending_review`. The main agent may present the
review package to the human reviewer (RNekhoda) and await explicit approval to transition the
validate checkpoint to `approved` and begin phase=review.
