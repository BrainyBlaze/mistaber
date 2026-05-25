# Validation Against XLOG Docs

Validation date: 2026-05-25

Validated against:

- `/home/dev/projects/xlog/docs/language-reference.md`
- `/home/dev/projects/xlog/docs/wcoj-architecture-guide.md`
- `/home/dev/projects/xlog/docs/wcoj-user-guide.md`
- `/home/dev/projects/xlog/docs/epistemic-solver-semantics-guide.md`

## Findings

### F1: Unsupported `xlog check` Command

Original bundle issue:

- `VALIDATION_CONTRACT.md` used `xlog check xlog/programs xlog/scenarios` as
  the expected static command.

XLOG doc basis:

- The language reference documents `xlog run`, `xlog prob`, `xlog explain`,
  `xlog repl`, and `xlog watch`.
- `xlog explain --format json <FILE>` is the documented static inspection path
  for parse, AST, stratification, RIR, optimized RIR, magic-set, WCOJ, and
  probability sections.

Correction:

- Static validation now uses `xlog explain --format json`.
- `xlog check` was removed from the contract.

### F2: Non-XLOG `text` Type In Ontology Catalog

Original bundle issue:

- `ontology/catalog.yaml` used `text` in predicate signatures.

XLOG doc basis:

- Supported scalar types are `u32`, `u64`, `i32`, `i64`, `f32`, `f64`, `bool`,
  and `symbol`.
- Semantic type aliases must be declared with `domain name: type.`

Correction:

- Catalog signatures now use `symbol`.
- Domain records now include `xlog_type: symbol`.
- The catalog now includes XLOG emission examples:
  `domain source_ref: symbol.` and `pred source_ref(source_ref, symbol).`

### F3: Scenario Expected Outputs Were Ambiguous

Original bundle issue:

- Scenario docs said scenarios "assert expected outputs," which could be read as
  encoding answer keys inside XLOG.

XLOG doc basis:

- XLOG outputs are selected with `?- atom.` queries.
- Constraints express impossible states, not expected-answer assertions.
- Dynamic database assertion forms are unsupported.

Correction:

- Scenario docs now say `.xlog` scenario files provide facts, rules,
  constraints, and `?-` queries.
- Expected answers live in QA evidence files and are compared externally by the
  validation runner.

### F4: WCOJ Eligibility Was Missing From Runtime Evidence

Original bundle issue:

- The validation contract did not distinguish ordinary runtime success from WCOJ
  eligibility, dispatch, fallback, or parity evidence.

XLOG doc basis:

- WCOJ is an optimization path, not the semantic contract.
- Eligible and dispatched are different states.
- Fallback is valid when row-set semantics are preserved.
- Forced WCOJ testing requires row-set parity with forced-off fallback.

Correction:

- Added `RUNTIME_COMPATIBILITY.md`.
- Added `Gate V4a: WCOJ Runtime Compatibility Gate`.
- Added WCOJ evidence slots to the evidence manifest, QA run, validation report,
  and GQM metrics.

### F5: Authority Worlds Needed Separation From Epistemic World Views

Original bundle issue:

- The system model used "world" language for legal authority contexts without
  explicitly separating that from XLOG epistemic world-view semantics.

XLOG doc basis:

- Epistemic source forms are bounded to `know`, `possible`, `not know`, and
  `not possible`.
- Epistemic mode is explicit with `#pragma epistemic_mode = faeel` or
  `#pragma epistemic_mode = g91`.
- Arbitrary epistemic programs are not fully production-certified outside the
  bounded accepted matrix.

Correction:

- Authority contexts are now described as ordinary relational modeling unless a
  slice explicitly uses XLOG epistemic literals.
- Added `Gate V5a: Epistemic Boundary Gate`.
- Added epistemic evidence slots to the evidence manifest, QA run, validation
  report, and GQM metrics.

## Remaining Design Constraints

- The bundle is a goal and workflow contract, not an executable XLOG corpus yet.
- The seed ontology is metadata. Actual `.xlog` emission must create legal
  `domain` and `pred` declarations.
- WCOJ evidence is required only for rules where the source shape makes it
  relevant or when tuning/certification claims are made.
- Epistemic evidence is required only for slices using XLOG epistemic literals.

