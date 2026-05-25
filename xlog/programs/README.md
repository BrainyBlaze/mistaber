# XLOG Programs

This directory will contain the executable Mistaber XLOG code.

Expected layout:

```text
programs/
  core/                  Canonical ontology and shared rules.
  worlds/                Authority, dispute, and modal-world rules.
  provenance/            Source, evidence, and verdict linkage rules.
  corpus/                Source-specific law encodings.
    <work>/
      <section>/
        <slice-id>.xlog
```

Rules:

- Public predicates must be grounded in `../ontology/catalog.yaml`.
- Alias predicates from `../ontology/aliases.yaml` must not be used in new XLOG.
- Private helpers must remain local to a slice.
- Every law rule must be linked to source provenance.
- Scenario-visible outputs must use canonical public predicates.

