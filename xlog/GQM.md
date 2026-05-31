# GQM Model

This file defines the Goal-Question-Metric model for the XLOG Mistaber goal
bundle. Metrics are operational: every metric must be computable from ledger
files, evidence manifests, XLOG outputs, GitHub state, or review verdicts.

## G0: Continuous Corpus Encoding System

Goal: encode the corpus continuously without allowing pending human review to
stall future work.

Questions:

- Q0.1: Are new source slices moving through the lifecycle?
- Q0.2: Are pending human reviews decoupled from active encoding?
- Q0.3: Are stale review artifacts detected automatically?

Metrics:

- M0.1: count of slices by lifecycle state.
- M0.2: median time from `candidate` to `awaiting_human`.
- M0.3: number of active encoding branches not blocked by human review.
- M0.4: number of awaiting-human items with a monitor check in the last 24
  hours.
- M0.5: number of slices idle for more than the configured stale threshold.

## G1: Source Comprehension

Goal: ensure source interpretation is traceable to authoritative corpus data.

Questions:

- Q1.1: Was every source acquired through Sefaria MCP?
- Q1.2: Are source references exact enough for human validation?
- Q1.3: Are semantic claims linked to source evidence?
- Q1.4: Were commentary and upstream linked sources expanded before review?

Metrics:

- M1.1: direct non-MCP source retrieval count. Target: 0.
- M1.2: percentage of source claims with exact ref or span evidence. Target:
  100 percent.
- M1.3: number of source fetch logs missing MCP tool metadata. Target: 0.
- M1.4: number of unresolved translation or version mismatches.
- M1.5: slices missing `linked-source-selection.yaml` after first-pass encoding.
  Target: 0 before human review.
- M1.6: selected linked sources without fetched text or recorded blocker. Target:
  0 before human review.

## G2: Ontology Grounding

Goal: maximize reuse of canonical predicates and minimize semantic drift.

Questions:

- Q2.1: Did the agent search the ontology before writing new public predicates?
- Q2.2: Are high-confidence matches reused automatically?
- Q2.3: Are aliases and near-duplicates prevented from entering core?
- Q2.4: Are new public concepts rare, justified, and reviewed?

Metrics:

- M2.1: public predicate grounding coverage. Target: 100 percent.
- M2.2: high-confidence auto-reuse rate. Target: 100 percent.
- M2.3: unreviewed new public predicate count. Target: 0.
- M2.4: near-duplicate predicate count. Target: 0 outside approved aliases.
- M2.5: private helper escape count. Target: 0.
- M2.6: number of top-k grounding ledgers missing atom or subgraph evidence.
  Target: 0.

## G3: XLOG Encoding

Goal: encode law slices as idiomatic, maintainable, explainable XLOG.

Questions:

- Q3.1: Does each rule map to an explicit semantic claim?
- Q3.2: Are provenance facts attached to each encoded law?
- Q3.3: Are module boundaries stable as the corpus grows?
- Q3.4: Was the slice re-encoded after commentary expansion?

Metrics:

- M3.1: rule-to-source claim coverage. Target: 100 percent.
- M3.2: rule-to-provenance coverage. Target: 100 percent.
- M3.3: number of rules with untyped or uncataloged predicates. Target: 0.
- M3.4: module boundary violations. Target: 0.
- M3.5: first-pass rules without second-pass outcomes. Target: 0 before human
  review.
- M3.6: commentary-introduced semantics without XLOG encoding or escalation.
  Target: 0.

## G4: Mechanical Validation

Goal: ensure encoded law runs, explains, and answers validation scenarios.

Questions:

- Q4.1: Do all relevant XLOG programs execute successfully?
- Q4.2: Do scenario outputs match expected legal conclusions?
- Q4.3: Are explanations and provenance stable?
- Q4.4: Did the slice avoid unrelated regressions?

Metrics:

- M4.1: static validation pass rate.
- M4.2: scenario pass rate. Target: 100 percent before human review.
- M4.3: explain JSON availability. Target: 100 percent where supported.
- M4.4: regression delta count outside slice scope. Target: 0.
- M4.5: nullary and zero-column result row-count correctness for relevant
  scenarios. Target: no ambiguous outputs.
- M4.6: WCOJ eligibility/dispatch evidence for affected high-join rules. Target:
  recorded when relevant.
- M4.7: forced WCOJ versus fallback row-set parity for tuning or certification
  runs. Target: 100 percent.
- M4.8: epistemic boundary documentation for slices using `know` or `possible`.
  Target: 100 percent.

## G5: Human Semantic Validation

Goal: obtain human approval for every encoded law before merge.

Questions:

- Q5.1: Does the review artifact include all evidence needed for validation?
- Q5.2: Is human approval explicit and machine-detectable?
- Q5.3: Are requested changes reflected in code and evidence?

Metrics:

- M5.1: review artifacts missing source citations, encoded formulas, scenarios,
  or full evidence links. Target: 0.
- M5.2: human verdicts using the required verdict schema. Target: 100 percent.
- M5.3: approved slices merged without final validation rerun. Target: 0.
- M5.4: time from human approval to merge validation completion.
- M5.5: changes-requested slices with refreshed evidence before re-review.
  Target: 100 percent.

## G6: Integration And Closure

Goal: keep the global XLOG system coherent as the corpus expands.

Questions:

- Q6.1: Are catalog, aliases, scenarios, and evidence ledgers synchronized?
- Q6.2: Can every merged law be traced end to end?
- Q6.3: Are drift and validation trends visible?

Metrics:

- M6.1: merged slices missing ledger closure. Target: 0.
- M6.2: end-to-end traceability coverage. Target: 100 percent.
- M6.3: ontology churn per 10 merged slices.
- M6.4: scenario coverage per predicate and per source tractate/topic.
- M6.5: unresolved drift alerts older than the configured SLA. Target: 0.
