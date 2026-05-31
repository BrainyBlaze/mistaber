# Validation Contract

Validation is evidence producing. A gate is not complete until the command, the
result, and the output location are recorded in the evidence manifest.

## Gate V1: Source Gate

Purpose:

- prove that source material came from Sefaria MCP;
- prove that every semantic claim is traceable.

Required evidence:

- `source-fetch-log.yaml`;
- source reference list;
- source claim table;
- translation/version notes when used.

Failure conditions:

- direct non-MCP retrieval for source text;
- missing exact source reference;
- claim without source support;
- unresolved source ambiguity not marked for escalation.

## Gate V1a: Commentary Source-Chain Gate

Purpose:

- prove that commentary and upstream linked sources were treated as semantic
  inputs, not as optional review notes;
- prevent Shulchan-Arukh-first encodings from entering human review without the
  second source pass.

Required evidence:

- `linked-source-selection.yaml`;
- fetched linked-source text artifacts under `sources/linked/`;
- source fetch log entries for every selected linked source;
- skipped-major-link reasons;
- commentary classification and source-claim updates.

Failure conditions:

- selected linked source lacks fetched text or a recorded blocker;
- major linked source is skipped without reason;
- commentary introduces semantic material that is absent from source claims;
- slice moves to human review while source-chain expansion is incomplete.

## Gate V2: Ontology Grounding Gate

Purpose:

- prevent predicate drift;
- force high-confidence canonical reuse;
- record uncertain ontology decisions.

Required evidence:

- `grounding-ledger.yaml`;
- top-k predicate candidates;
- atom/example matches;
- subgraph matches;
- public predicate inventory for changed XLOG files.

Failure conditions:

- public predicate missing from ontology catalog;
- alias used where canonical predicate is required;
- high-confidence match not reused;
- new public predicate without review payload;
- private helper leaks into public scenario or cross-module contract.

The grounding gate must be rerun after commentary expansion. New or preserved
public predicates, authority worlds, and rule intents all require fresh top-k
grounding evidence from the expanded source chain.

## Gate V3: Static XLOG Gate

Purpose:

- verify parseability, module boundaries, type safety, negation safety, and
  style invariants.

Required evidence:

- command transcript;
- touched XLOG file list;
- static diagnostic output.

Expected commands:

```bash
xlog explain --format json xlog/scenarios/<slice>/<scenario>.xlog
```

`xlog explain` is the documented static inspection path. It must record parse,
AST, predicate schema, stratification, RIR, optimized RIR, magic-set, WCOJ, and
probability sections when applicable. Unknown or unavailable sections must carry
a typed reason from XLOG, not be silently ignored.

Failure conditions:

- parse error;
- undefined public predicate;
- type mismatch against declared scalar or domain types;
- unbound variable in negated atom;
- unstratifiable deterministic negation;
- module import cycle;
- uncataloged public predicate;
- scenario depends on private helper.

## Gate V3a: Second-Pass Re-Encoding Gate

Purpose:

- prove that each seif was re-encoded after commentary expansion;
- prove that commentaries were allowed to add or change semantics, worlds, and
  rules.

Required evidence:

- second-pass claim/rule outcome ledger;
- refreshed XLOG program artifact or explicit rule-by-rule preservation record;
- refreshed grounding ledger after commentary expansion;
- refreshed scenarios for any new commentary semantics;
- validation report identifying preserved, refined, split, rejected, and
  escalated first-pass items.

Failure conditions:

- first-pass rule has no second-pass outcome;
- first-pass XLOG is reused wholesale without commentary-based review;
- new commentary semantics lack XLOG representation or escalation;
- ontology grounding was not rerun after commentary expansion;
- scenarios were not refreshed after rule, world, exception, or boundary-case
  changes.

## Gate V4: Runtime Scenario Gate

Purpose:

- prove that encoded rules produce expected conclusions.

Required scenario classes:

- positive case where the law applies;
- negative case where the law does not apply;
- boundary case at a condition edge;
- conflict or dispute case when the source contains authority divergence;
- provenance case proving the conclusion points back to source facts.

Expected commands:

```bash
xlog run xlog/scenarios/<slice>/<scenario>.xlog
xlog explain --format json xlog/scenarios/<slice>/<scenario>.xlog
```

Expected legal answers are enforced by real XLOG scenarios. Scenario `.xlog`
files provide facts, rules, constraints, and `?-` queries; their XLOG
constraints are the machine oracle. QA evidence files record the expected legal
answers for human review and traceability only. The validation runner records
`xlog run` and `xlog explain` exit status and artifacts; it must not implement
string, word-presence, or transcript-substring assertions.

Failure conditions:

- missing scenario class;
- output mismatch;
- ambiguous nullary or zero-column result row count;
- runtime path bypasses production execution.

## Gate V4a: WCOJ Runtime Compatibility Gate

Purpose:

- ensure legal encodings do not confuse XLOG optimizer eligibility with semantic
  correctness.

Rules:

- WCOJ is an optimization path, not the law semantics.
- Eligible and dispatched are different states.
- Fallback execution is valid when row-set semantics are preserved.
- Forced WCOJ experiments require forced-off fallback row comparison.
- Row-set equality is required; row order is not unless a sorted-output contract
  is being tested.

Required evidence:

- WCOJ eligibility and selected execution path from `xlog explain --format json`;
- source shape for any rule expected to be WCOJ eligible;
- join-key scalar classes for relevant predicates;
- fallback rows and WCOJ rows when dispatch is forced;
- dispatch counters when runtime counters are available.

Failure conditions:

- treating WCOJ fallback as a semantic failure;
- claiming WCOJ production evidence without route counters or explain evidence;
- mixed unsupported join-key widths in a forced WCOJ path;
- row-set mismatch between forced WCOJ and forced-off fallback.

## Gate V5: Explain And Provenance Gate

Purpose:

- prove that conclusions are explainable from source and rule facts.

Expected commands:

```bash
xlog explain --format json xlog/scenarios/<slice>/<scenario>.xlog
```

Required evidence:

- explain JSON or documented equivalent;
- source-to-rule-to-conclusion path;
- rule ids and source references.

Failure conditions:

- conclusion has no source path;
- explanation points to stale or unrelated source;
- explain output cannot distinguish competing authorities when the source does.

## Gate V5a: Epistemic Boundary Gate

Purpose:

- prevent ordinary authority-world modeling from being confused with XLOG
  epistemic solver semantics.

Rules:

- Mistaber authority worlds are ordinary relational modeling unless the source
  explicitly uses XLOG epistemic literals.
- XLOG epistemic programs must declare the intended mode with
  `#pragma epistemic_mode = faeel` or `#pragma epistemic_mode = g91`.
- Accepted source forms are bounded to `know`, `possible`, `not know`, and
  `not possible` literals over ordinary atoms.
- Nested epistemic operators are rejected.
- Arbitrary epistemic programs must not be claimed production-complete just
  because bounded fixtures pass.

Required evidence when epistemic literals are used:

- explicit epistemic mode;
- accepted source-form inventory;
- direct CLI/runtime pilot for the slice if supported by the current XLOG build;
- focused XLOG epistemic certification commands or their recorded equivalent;
- rejection evidence for unsupported forms.

Failure conditions:

- using epistemic literals without mode and boundary documentation;
- lowering epistemic literals through raw ordinary RIR when XLOG rejects them;
- consuming unvalidated world-view guesses as solver or probability evidence;
- claiming full G91/FAEEL parity outside the bounded accepted matrix.

## Gate V6: Regression Gate

Purpose:

- ensure the slice did not change unrelated law behavior.

Required evidence:

- affected predicate list;
- affected scenario list;
- regression command transcript;
- before/after output comparison where applicable.

Failure conditions:

- unrelated scenario delta;
- ontology catalog change without updated dependent scenarios;
- evidence manifest omits a changed public contract.

## Gate V7: Human Review Gate

Purpose:

- ensure semantic correctness is approved by a human before merge.

Required evidence:

- GitHub PR or discussion URL;
- complete review template;
- human verdict in required schema;
- commit hash approved by the human or explicit approval of latest revision.

Failure conditions:

- merge before human approval;
- approval applies to older code after semantic changes;
- missing source, formula, scenario, or evidence links in the review artifact.
- human review requested before commentary source-chain and second-pass
  re-encoding gates pass.

## Gate V8: Merge Validation Gate

Purpose:

- verify the final branch state after human approval.

Required evidence:

- final validation report;
- branch diff scope check;
- ledger closure update;
- merge commit or merged PR link.

Failure conditions:

- machine gate fails after approval;
- branch contains unrelated changes;
- ontology/evidence/ledger files not synchronized;
- merge performed without recorded verdict.

## Evidence Manifest

Every slice must maintain a manifest using
[templates/evidence-manifest.yaml](templates/evidence-manifest.yaml).

The manifest must include:

- source acquisition artifacts;
- grounding artifacts;
- XLOG files;
- scenario files;
- command transcripts;
- validation outputs;
- GitHub review links;
- human verdict file or comment reference.
