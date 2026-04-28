---
phase: commit
session_id: yd_87-6
siman: 87
seif: 6
generated_at: "2026-04-28T14:00:00Z"
validator_version: 1
passed: true
items:
  - key: all_prior_checkpoints_approved
    required: true
    passed: true
    detail: "corpus-prep: approved; hll-encode: approved; validate: approved; review: approved"

  - key: archive_dir_exists
    required: true
    passed: true
    detail: "mistaber/corpus/yoreh_deah/siman_87/seif_6/ created with 10 artifacts + tests/ subdirectory"

  - key: dsl_source_archived
    required: true
    passed: true
    detail: "mistaber/dsl/corpus/yd_87/seif_6.hll exists (untracked, staged for commit)"

  - key: ontology_output_regenerated
    required: true
    passed: true
    detail: "mistaber/ontology/corpus/yd_87/seif_6.lp exists; build complete (37 files, 0 warnings)"

  - key: corpus_manifest_updated
    required: true
    passed: true
    detail: "mistaber/corpus/corpus-manifest.yaml: seif_6 row added with status=complete, 46 rules, 26 makor, 4 worlds, 5 encoding decisions, reviewer=human"

  - key: ruff_check
    required: true
    passed: true
    detail: "ruff check . → All checks passed"

  - key: ruff_format
    required: true
    passed: true
    detail: "ruff format --check . → 275 files already formatted"

  - key: mypy
    required: true
    passed: true
    detail: "mypy --config-file pyproject.toml → Success: no issues found in 123 source files"

  - key: pytest_backend
    required: true
    passed: true
    detail: "cd dashboard/backend && PYTHONPATH=. pytest tests/ -q → 193 passed in 54.29s"

  - key: pytest_plugin
    required: true
    passed: true
    detail: "cd marketplace/plugins/mistaber-skills && pytest tests/ -q → 63 passed in 2.23s"

  - key: pytest_engine
    required: true
    passed: true
    detail: "pytest tests/ -q (repo root) → 732 passed in 249.71s"

findings_summary: |
  11/11 required items passed. All test suites green (193+63+732=988 total).
  Build clean. Corpus manifest updated. Archive complete. Ready to commit.
---

# Validation Report — Phase: commit

**Session:** yd_87-6  
**Siman/Seif:** YD 87:6  
**Generated:** 2026-04-28  

## Summary

All 11 required items passed. Commit phase is **ready to proceed**.

## Item-by-Item Findings

All items passed — see frontmatter for details.

## Files Ready to Stage

### DSL source (source of truth)
- `mistaber/dsl/corpus/yd_87/seif_6.hll` — new seif file (untracked → new)
- `mistaber/dsl/corpus/yd_87/base.hll` — modified (chalav guards + dam subcategory)
- `mistaber/dsl/corpus/yd_87/seif_1.hll` — modified (cooking_method_type enum additions)
- `mistaber/dsl/schema/sorts.hll` — modified (new food_category values)
- `mistaber/dsl/corpus/yd_87/manifest.yaml` — new siman manifest
- `mistaber/dsl/vocabulary/base.yaml` — modified (new predicates)

### Generated ontology (compiled output)
- `mistaber/ontology/corpus/yd_87/seif_6.lp` — new compiled file
- `mistaber/ontology/corpus/yd_87/base.lp` — modified
- `mistaber/ontology/meta.lp` — modified

### Corpus archive + manifest
- `mistaber/corpus/yoreh_deah/siman_87/seif_6/` (10 artifacts + 3 tests)
- `mistaber/corpus/corpus-manifest.yaml` — seif_6 row added
