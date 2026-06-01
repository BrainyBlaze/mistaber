# Mistaber Skills Adaptation For XLOG

The existing `mistaber-skills` plugin defines a five-phase HLL/ASP workflow:

```text
corpus-prep -> hll-encode -> validate -> review -> commit
```

The XLOG rebuild keeps the useful discipline from that system but changes the
target runtime, merge model, and review cadence.

## Key Changes

| Old Mistaber skill behavior | XLOG goal-bundle behavior |
| --- | --- |
| HLL is the source of truth. | `.xlog` programs are the source of truth. |
| ASP/clingo compilation is the validation substrate. | XLOG runtime, stats, and explain evidence are the validation substrate. |
| Human checkpoint approval is required before each next phase. | Human semantic approval is required before merge; later slices continue while review is pending. |
| Predicate registry is read from HLL DSL/vocabulary artifacts. | Public atoms are grounded through the XLOG ontology catalog, alias registry, and graph search. |
| Commit finalizes a reviewed seif. | Merge automation finalizes a reviewed PR and updates all XLOG ledgers. |

## Skill Crosswalk

### `using-mistaber`

Original role:

- entry point;
- explains phase order;
- enforces human checkpoint discipline;
- requires reading phase skills and session state.

XLOG adaptation:

- replaced by [GOAL_BUNDLE.md](GOAL_BUNDLE.md) and [WORKFLOW.md](WORKFLOW.md);
- keeps explicit lifecycle states and DoD checks;
- changes blocking behavior so pending human review does not stop new slice
  selection;
- keeps worktree and artifact discipline.

GDSD mapping:

- G0 Continuous Corpus Encoding System;
- G6 Integration And Closure.

GQM mapping:

- M0.1 lifecycle counts;
- M0.4 monitor freshness;
- M6.2 traceability coverage.

### `corpus-prep`

Original role:

- fetch primary text and commentaries from Sefaria MCP;
- build derivation chains;
- identify machloket;
- create corpus artifacts;
- elicit interpretive decisions.

XLOG adaptation:

- remains mandatory source-comprehension phase;
- outputs source fetch logs and source claim tables under `xlog/evidence/`;
- no direct HTTP fallback;
- derivation chains become provenance inputs for XLOG rules;
- interpretive decisions become human-visible source claims and review items;
- commentary and upstream source expansion is mandatory before human review,
  because those sources may add semantics, worlds, exceptions, and rules.

GDSD mapping:

- G1 Source Comprehension.

GQM mapping:

- M1.1 direct non-MCP retrieval count;
- M1.2 source claim traceability;
- M1.3 source fetch log completeness.

### `hll-encode`

Original role:

- map source statements to HLL and ASP predicates;
- use HLL directives for vocabulary, worlds, makor, madrega, and output;
- encode machloket with world scoping and overrides.

XLOG adaptation:

- becomes XLOG encoding;
- no HLL directives and no old DSL compatibility layer;
- every public predicate must pass ontology grounding before use;
- modal/world encoding is implemented in XLOG idioms and validated through XLOG
  execution paths;
- provenance facts replace directive-only source attribution;
- every seif receives a mandatory second-pass XLOG re-encoding after commentary
  expansion, with each first-pass claim and rule preserved, refined, split,
  rejected, or escalated.

GDSD mapping:

- G2 Ontology Grounding;
- G3 XLOG Encoding.

GQM mapping:

- M2.1 public predicate grounding coverage;
- M2.2 high-confidence auto-reuse rate;
- M3.1 rule-to-source claim coverage;
- M3.2 rule-to-provenance coverage.

### `validate`

Original role:

- compile HLL;
- run Mistaber engine checks;
- create natural-language QA set;
- run scenario files;
- translate atoms and traces;
- run technical health tests.

XLOG adaptation:

- validates XLOG programs and scenarios directly;
- uses `xlog run`, stats outputs, and `xlog explain`;
- keeps QA separation between natural-language questions and executable
  scenario setup;
- records evidence manifests and validation reports for each slice;
- treats explain/provenance evidence as load-bearing;
- fails human-review readiness when commentary source-chain expansion or
  second-pass re-encoding evidence is missing.

GDSD mapping:

- G4 Mechanical Validation.

GQM mapping:

- M4.1 static validation pass rate;
- M4.2 scenario pass rate;
- M4.3 explain JSON availability;
- M4.4 regression delta count.

### `review`

Original role:

- assemble a review package;
- present halachic, technical, and encoding-decision checklists;
- obtain final human approval before commit.

XLOG adaptation:

- creates a GitHub PR or Discussion using required templates;
- includes full source, grounding, XLOG, scenario, validation, and evidence
  links;
- uses a parseable verdict schema;
- does not block the encoding agent from starting later slices.

GDSD mapping:

- G5 Human Semantic Validation.

GQM mapping:

- M5.1 complete review artifacts;
- M5.2 verdict schema compliance;
- M5.5 refreshed evidence after requested changes.

### `commit`

Original role:

- verify prior checkpoints;
- archive artifacts;
- update manifests;
- commit, push, and create a PR.

XLOG adaptation:

- becomes merge automation;
- polls PRs/discussions for human verdicts;
- reruns machine gates after approval;
- verifies branch scope;
- merges only reviewed XLOG slice changes;
- updates goal, ontology, scenario, and evidence indexes.

GDSD mapping:

- G6 Integration And Closure.

GQM mapping:

- M5.3 approved slices merged without final rerun;
- M6.1 merged slices missing ledger closure;
- M6.2 end-to-end traceability coverage.

### `encoding-validator` Agent

Original role:

- read-only validator for phase DoD artifacts.

XLOG adaptation:

- validates V1 through V8 gates in [VALIDATION_CONTRACT.md](VALIDATION_CONTRACT.md);
- writes gate-specific reports;
- does not fix code;
- fails closed on missing source, grounding, scenario, explain, review, or merge
  evidence.

## Hook Crosswalk

| Existing hook | XLOG replacement |
| --- | --- |
| `sefaria-guard` and `sefaria-logger` | Source gate requiring Sefaria MCP logs. |
| `ontology-guard` | Ontology grounding gate, alias rejection, and top-k evidence. |
| `encoding-guard` | XLOG static gate and public predicate inventory. |
| `clingo-guard` | XLOG runtime-path guard; raw clingo is irrelevant to the new runtime. |
| `phase-gate` | Goal-ledger state machine. |
| `validation-handler` and `validator-gate` | V1-V8 validation contract and evidence manifest. |
| `git-commit-guard` | Human verdict plus final validation merge gate. |
| `path-validator` | Worktree and branch-scope validation before merge. |
| `checkpoint-enforcement` | Non-blocking review monitor plus merge-blocking human approval. |

## Review Cadence Change

The old workflow stops after each phase and asks the user directly. The XLOG
workflow still requires human validation, but it moves that validation to an
asynchronous PR/discussion artifact.

This preserves the key safety property:

- no encoded law merges without human approval.

It removes the throughput bottleneck:

- the agent can continue encoding later slices while prior slices await review.

## Required Replacement Artifacts

| Old artifact | XLOG artifact |
| --- | --- |
| `.mistaber-artifacts/corpus-sources-*.yaml` | `xlog/evidence/<slice>/source-fetch-log.yaml` and `source-claims.yaml` |
| `.hll` source files | `xlog/programs/**/*.xlog` |
| generated `.lp` ontology | XLOG program modules and runtime outputs |
| HLL validation report | `xlog/evidence/<slice>/validation-report.md` |
| review package | PR or discussion generated from `xlog/templates/` |
| commit checkpoint metadata | `goal-ledger.yaml`, evidence manifest, GitHub PR state |
