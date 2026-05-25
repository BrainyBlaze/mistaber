# XLOG Validation Scenarios

Scenarios are executable XLOG programs that validate a source slice.

Expected layout:

```text
scenarios/
  <slice-id>/
    positive.xlog
    negative.xlog
    boundary.xlog
    conflict.xlog
    provenance.xlog
```

Required scenario classes:

- positive: the encoded law applies;
- negative: the encoded law does not apply;
- boundary: a condition edge is tested;
- conflict: authorities or source claims diverge, when applicable;
- provenance: output can be traced to source evidence.

Rules:

- Scenarios must import the relevant corpus modules.
- Scenarios must use `?-` queries for user-facing outputs.
- Expected outputs belong in QA evidence files and must use canonical public
  predicates.
- Private helper predicates must not appear in user-facing expected outputs.
- Each scenario must be listed in the evidence manifest and validation report.
