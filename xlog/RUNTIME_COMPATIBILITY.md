# XLOG Runtime Compatibility

This bundle must stay aligned with the XLOG language, WCOJ, and epistemic
runtime contracts.

## Language Surface

New XLOG code must use documented source forms:

- `pred name(types).` for predicate declarations;
- `domain name: type.` for semantic type aliases;
- facts and rules ending in `.`;
- `?- atom.` queries for output;
- `private pred` for module-local implementation relations;
- `use module.` or `use module::{pred}` for imports;
- `#pragma key = value` only for supported pragmas.

Supported scalar types are:

- `u32`
- `u64`
- `i32`
- `i64`
- `f32`
- `f64`
- `bool`
- `symbol`

The ontology catalog may define domain names such as `source_ref` or `rule_id`,
but emitted `.xlog` must map each domain to a supported scalar type.

## Scenario Output Contract

Scenarios encode their machine-checkable expectations as XLOG constraints.

A scenario file should:

1. import the relevant modules with `use`;
2. declare or provide scenario facts;
3. include `?-` queries for user-visible conclusions;
4. include constraints for required and forbidden outcomes when the scenario is
   used as a validation oracle.

QA evidence files record expected answers for human review and traceability.
The validation runner records `xlog run` and `xlog explain` status and
artifacts; it must not implement string, word-presence, or transcript-substring
assertions.

## WCOJ Boundary

WCOJ is a production optimization path for certified positive relational join
families. It does not define the law semantics.

Current user-facing facts:

- triangle is a production WCOJ route;
- 4-cycle is production but adaptive routing is opt-in;
- K=5 and K=6 cliques are production after planner cost gates;
- K=7 and K=8 are not current user promises;
- two-atom `ChainJoin` is not paper WCOJ;
- arbitrary deep join trees are not automatically WCOJ.

Fallback is not an error. Every promoted `MultiWayJoin` carries an embedded
fallback plan whose row set must equal the dispatch row set.

For tuning or certification, record:

- source shape;
- runtime config;
- compiler config;
- environment;
- stats snapshot source;
- fallback rows;
- WCOJ rows;
- dispatch counters;
- elapsed fallback;
- elapsed WCOJ;
- block work unit;
- notes.

## Epistemic Boundary

Mistaber authority contexts are ordinary relational facts unless a slice
explicitly uses XLOG epistemic literals.

If a slice uses epistemic literals, it must:

- declare `#pragma epistemic_mode = faeel` or `#pragma epistemic_mode = g91`;
- stay inside accepted bounded source forms unless the current XLOG build proves
  a broader path;
- record whether `xlog run` is accepted for that exact program;
- record rejection evidence for forms that XLOG declines;
- avoid claiming full epistemic parity outside the current accepted matrix.

Accepted source literal families are:

- `know atom(...)`
- `possible atom(...)`
- `not know atom(...)`
- `not possible atom(...)`

Nested epistemic operators are invalid.
