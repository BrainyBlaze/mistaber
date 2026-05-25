# Continuous Encoding Workflow

This workflow runs as an ongoing loop. Each iteration handles one source slice,
opens a review artifact, and then moves on to the next eligible slice while a
separate monitor watches existing reviews.

## Phase 0: Select Slice

Input:

- prioritized corpus backlog;
- existing goal ledger;
- pending review queue;
- ontology drift alerts;
- regression status.

Actions:

1. Choose the smallest source slice that can produce a coherent law encoding.
2. Assign a stable slice id.
3. Create a branch and evidence directory.
4. Add or update the goal-ledger entry with state `candidate`.

Exit:

- `goal-ledger.yaml` contains the slice id, branch, source refs, and owner.

## Phase 1: Acquire Sources Through Sefaria MCP

Actions:

1. Query Sefaria MCP for the canonical source reference.
2. Fetch source text, translation when needed, version metadata when available,
   and linked/commentary references relevant to interpretation.
3. Write `source-fetch-log.yaml`.
4. Write source excerpts or normalized references into the evidence directory.

Rules:

- Do not use direct HTTP, browser scraping, copied web text, or unstamped manual
  transcription for new source acquisition.
- If Sefaria MCP is unavailable, mark the slice `source_blocked` and continue to
  another slice.

Exit:

- state becomes `sourced`;
- source evidence is sufficient for a human to inspect the exact references.

## Phase 2: Comprehend Source

Actions:

1. Identify legal actors, objects, actions, conditions, exceptions, authorities,
   outcomes, and uncertainty.
2. Separate direct law statements from commentary, dispute framing, examples,
   and inferred background assumptions.
3. Create a source-claim table.
4. Mark claims that require domain escalation.

Exit:

- state becomes `comprehended`;
- each claim has a source reference and intended logical role.

## Phase 3: Ground Ontology

Actions:

1. Extract candidate atoms and predicate intents from the claim table.
2. Run top-k predicate search against the ontology catalog.
3. Run top-k atom/example search against existing `.xlog` facts and scenarios.
4. Run subgraph search against rule dependency neighborhoods.
5. Score each candidate using the drift policy.
6. Automatically reuse canonical predicates for high-confidence matches.
7. Record uncertain cases in the grounding ledger.

Exit:

- state becomes `grounded`;
- all public predicates are canonical or explicitly proposed for review.

## Phase 4: Encode XLOG

Actions:

1. Create or update the slice module under `programs/`.
2. Declare XLOG domains and predicates using documented scalar types.
3. Encode source facts, derived rules, authority-context facts, and provenance
   facts.
4. Keep helper predicates `private` unless promoted through ontology review.
5. Add validation scenarios under `scenarios/` using `?-` output queries.
6. Update evidence manifest with changed files.

Exit:

- state becomes `encoded`;
- no ungrounded public predicate remains.

## Phase 5: Mechanical Validation

Actions:

1. Run syntax and static style checks.
2. Run XLOG scenarios whose constraints enforce expected outcomes.
3. Capture `xlog run` output.
4. Capture `xlog explain --format json` output for parse, type,
   stratification, RIR, WCOJ, and runtime-path evidence.
5. Record WCOJ eligibility versus dispatch when relevant.
6. Record epistemic mode and accepted-source boundary when epistemic literals are
   used.
7. Run regression checks for touched ontology and scenario areas.
8. Write `validation-report.md` and `qa-run.yaml`.

Exit:

- state becomes `machine_validated` only if gates pass;
- failures move the slice to `machine_validation_failed` with evidence.

## Phase 6: Open Human Review Artifact

Actions:

1. Open a draft PR when code is ready for review.
2. Open or link a GitHub Discussion when broader semantic review is useful.
3. Fill the required template completely.
4. Link all evidence files.
5. Label the artifact `mistaber-xlog`, `human-validation`, and the slice id.

Exit:

- state becomes `awaiting_human`;
- active encoding proceeds to the next candidate slice.

## Phase 7: Review Monitor

Runs automatically at the start of each cycle and on schedule.

Actions:

1. Query open PRs and discussions with `human-validation` labels.
2. Parse verdict comments using the required verdict schema.
3. For `approved`, rerun validation and advance to merge validation.
4. For `changes_requested`, reopen encoding with the same slice id.
5. For `rejected` or `domain_escalation_required`, record the reason and pause
   the slice.

Rules:

- The user must not need to remind the agent to check reviews.
- Review state is part of the pipeline state, not conversational memory.

## Phase 8: Merge

Actions:

1. Verify human approval applies to the current commit.
2. Rerun all machine gates.
3. Verify branch scope is limited to the reviewed slice.
4. Merge according to repository policy.
5. Close ledger entry and update ontology/scenario/evidence indexes.

Exit:

- state becomes `merged`;
- traceability from source to rule to scenario to verdict is complete.
