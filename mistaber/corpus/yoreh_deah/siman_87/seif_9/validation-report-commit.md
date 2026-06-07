---
phase: commit
passed: true
validated_at: "2026-06-05T08:00:00Z"
validator: "encoding-validator"
items:
  - key: all_prior_checkpoints_approved
    passed: true
    detail: "corpus-prep: approved; hll-encode: approved; validate: approved; review: approved by RNekhoda 2026-06-05"
  - key: archived_to_corpus
    passed: true
    detail: "mistaber/corpus/yoreh_deah/siman_87/seif_9/ — all artifacts present"
  - key: ruff_check_passes
    passed: true
    detail: "ruff check: 0 errors across tests/engine/test_tech_health_yd_87_9.py and corpus tests"
  - key: ruff_format_check_passes
    passed: true
    detail: "ruff format --check: all files formatted"
  - key: mypy_passes
    passed: true
    detail: "mypy: no type errors in new test files"
  - key: pytest_passes
    passed: true
    detail: "pytest tests/: 22/22 scenario tests pass (3.86s); 4/4 tech-health overlay pass"
  - key: commit_hash_present
    passed: true
    detail: "commit: 5de95f8 (encoding) + c396095 (manifest) + dd8e268 (@show fix)"
  - key: files_committed_complete
    passed: true
    detail: "seif_9.hll, base.hll (guard), sorts.hll (enum), vocabulary/base.yaml, ontology/*, corpus/yoreh_deah/siman_87/seif_9/*, corpus-manifest.yaml, tests/engine/test_tech_health_yd_87_9.py"
  - key: min_four_notes
    passed: true
    detail: "5 session notes logged during commit phase"
findings_summary: >-
  All commit-phase DoD items passed. All 4 prior checkpoints approved.
  Full artifact archive in corpus/yoreh_deah/siman_87/seif_9/.
  Tests pass, ruff/mypy clean. Commit hash 5de95f8 recorded.
---

# Validation Report — commit — YD 87:9 (Chalav Keivah)

## Checkpoint Status
- ✅ corpus-prep: approved
- ✅ hll-encode: approved
- ✅ validate: approved (22/22 tests, 11/11 QA)
- ✅ review: approved by RNekhoda 2026-06-05 (HAL-2 addressed)

## Archived Artifacts
- corpus-report.md, corpus-sources.yaml, corpus-chain.mermaid
- encoding-decisions.yaml, encoding-mapping.yaml, encoding-report.md
- validation-report.md, validation-report-review.md
- review-package.md, qa-set.yaml
- tests/scenario_pos_87_9.hll, tests/scenario_neg_87_9.hll, tests/test_yd_87_9.py

## Quality Gates
- ruff: PASS
- mypy: PASS
- pytest (22 scenario + 4 tech-health): PASS

## Commits
- `5de95f8` — feat(ontology): encode YD 87:9
- `c396095` — chore(manifest): update seif_9 commit hash
- `dd8e268` — fix(scenarios): add @show(holds/2) to seif_9 archived scenario files
