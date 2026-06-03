## Summary
- Expanded YD 101:4 from two direct seif claims into fetched linked-commentary source-chain semantics.
- Reworked the slice as modular XLOG: public runtime rules plus schema, source, authority, and taxonomy modules.
- Added executable boundaries for calf hedera de-kanta local importance, goose-fat skin local practice, doubt leniency, and the Taz vs Nekudot/Kereti cut-piece split.
- Selected 12 Sefaria-fetched classical linked commentary refs; skipped 0.

## Validation
- Machine validation: pass after second-pass re-encoding with `xlog-cli 0.9.2`.
- Scenario rows: positive 3, negative 0, boundary 5, conflict 3, provenance 82.
- Evidence: `qa-run.yaml`, `validation-report.md`, `linked-source-selection.yaml`, `source-claims.yaml`, `second-pass-outcomes.yaml`, `grounding-ledger.yaml`.

## Human review notes
- The first-pass claims/rules were preserved after source-chain refinement in `second-pass-outcomes.yaml`.
- No direct HTTP or copied source text was used; selected linked source texts are recorded under `sources/linked/`.
- Public predicates reuse the existing ontology surface: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `conflict`, and `normative_outcome`.
