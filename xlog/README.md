# Mistaber XLOG Goal Bundle

This directory is the operational bundle for rebuilding Mistaber on XLOG.

The goal is not to translate the old ASP or custom HLL DSL mechanically. The
goal is to encode Jewish legal source material as `.xlog` programs with a
continuous, evidence-backed workflow that keeps ontology, code, scenarios,
human review, and merge automation in sync.

## Hard Requirements

- XLOG is the executable source of truth for encoded law.
- Sefaria MCP is mandatory for source and corpus access.
- Direct Sefaria HTTP scraping, browser scraping, or hand-entered source text is
  forbidden for new source acquisition.
- Every encoded law requires human semantic validation before merge.
- Human validation must not block continued encoding work on later slices.
- Every seif requires commentary/upstream source expansion and second-pass
  re-encoding before it is ready for human semantic validation.
- A high-confidence ontology match must automatically reuse the canonical
  predicate.
- New public predicates require a recorded grounding decision and review.
- Evidence files are part of the deliverable, not optional attachments.

## Reading Order

1. [GOAL_BUNDLE.md](GOAL_BUNDLE.md) - GDSD goal system and lifecycle.
2. [GQM.md](GQM.md) - measurable quality model.
3. [SKILLS_ADAPTATION.md](SKILLS_ADAPTATION.md) - conversion of Mistaber skills into the XLOG GDSD/GQM loop.
4. [SYSTEM_MODEL.md](SYSTEM_MODEL.md) - target XLOG architecture.
5. [ONTOLOGY_GROUNDING.md](ONTOLOGY_GROUNDING.md) - drift prevention and reuse.
6. [RUNTIME_COMPATIBILITY.md](RUNTIME_COMPATIBILITY.md) - XLOG syntax, WCOJ, and epistemic runtime boundaries.
7. [XLOG_DOC_VALIDATION.md](XLOG_DOC_VALIDATION.md) - validation findings against current XLOG docs.
8. [WORKFLOW.md](WORKFLOW.md) - continuous non-blocking encoding loop.
9. [VALIDATION_CONTRACT.md](VALIDATION_CONTRACT.md) - mechanical validation gates.
10. [HUMAN_VALIDATION.md](HUMAN_VALIDATION.md) - async human review and merge gate.
11. [SOURCE_CHAIN_EXPANSION.md](SOURCE_CHAIN_EXPANSION.md) - linked source text expansion gate.

## Directory Map

```text
xlog/
  GOAL_BUNDLE.md             Root GDSD bundle.
  GQM.md                     Goal-question-metric model.
  SYSTEM_MODEL.md            Target XLOG program model.
  ONTOLOGY_GROUNDING.md      Predicate and concept grounding contract.
  WORKFLOW.md                Continuous encoding workflow.
  VALIDATION_CONTRACT.md     Validation gates and evidence contract.
  HUMAN_VALIDATION.md        PR/discussion and human verdict workflow.
  SKILLS_ADAPTATION.md       Mapping from mistaber-skills to XLOG GDSD/GQM.
  RUNTIME_COMPATIBILITY.md   XLOG syntax, WCOJ, and epistemic boundaries.
  XLOG_DOC_VALIDATION.md     Findings from validation against XLOG docs.
  SOURCE_CHAIN_EXPANSION.md  Linked source text expansion gate.
  goal-ledger.yaml           Current goal bundle registry.
  gqm-metrics.yaml           Machine-readable metric registry.
  review-monitor.yaml        Automated GitHub verdict monitor contract.
  ontology/
    catalog.yaml             Starter canonical ontology catalog.
    aliases.yaml             Alias and duplicate-prevention registry.
    drift-policy.yaml        Grounding thresholds and drift gates.
  programs/
    README.md                Intended XLOG module layout.
  scenarios/
    README.md                Validation scenario layout.
  evidence/
    README.md                Evidence artifact layout and retention rules.
  encoding-plans/
    *.yaml                   Machine-readable corpus sequencing plans.
  templates/
    *.md, *.yaml             Per-law reusable templates.
```

## Completion Definition

A law slice is complete only when all of these are true:

- The source text was fetched through Sefaria MCP and logged.
- Relevant commentary and upstream sources were selected, fetched through
  Sefaria MCP, classified, and logged.
- Source claims are traceable to exact references.
- The slice was re-encoded in a second pass after commentary expansion, with
  every first-pass claim and rule preserved, refined, split, rejected, or
  escalated.
- Every public atom is grounded to the ontology catalog.
- The `.xlog` encoding runs under the required XLOG runtime path.
- Validation scenarios include positive, negative, boundary, and conflict cases.
- `xlog run` and `xlog explain` evidence is captured.
- A human reviewer approved the semantic mapping.
- Merge automation verified the branch and merged only the approved slice.
