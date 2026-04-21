"""Mistaber Lean audit tooling.

Two entry points:
- `extract_snapshot.py`: ontology/build metadata → `lean/snapshot/snapshot.json`
  (deterministic canonical JSON).
- `generate_report.py`: `lean/claims/ledger.yaml` + `lean/audit/lean_summary.json`
  → `lean/audit/report.{md,json}`.

The extractor does not parse arbitrary ASP. It recognises only the small,
normalized shapes emitted by `mistaber/dsl/build.py` for accessibility
edges (`kripke_rules.lp`), rule scope/override (`priorities.lp`), safek
cases (`safek.lp`), and world-level `asserts/2` facts (each `worlds/*.lp`).
Anything else is recorded under `unsupported`, which triggers an
`artifact-mismatch` classification in the downstream audit report.
"""

__all__: list[str] = []
