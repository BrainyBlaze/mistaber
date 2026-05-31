# Human Validation Workflow

Every encoded law requires human semantic validation before merge. The pipeline
continues encoding other slices while a slice waits for review.

## Review Artifact Choice

Use a draft PR when the slice contains code changes ready for validation.

Use a GitHub Discussion when:

- the semantic question is broader than a single code diff;
- the source requires domain interpretation before the final encoding;
- multiple possible encodings need human selection.

If a discussion approves a final encoding, merge still occurs through a PR that
links the discussion and reruns validation.

## Required Labels

Every review artifact must include:

- `mistaber-xlog`;
- `human-validation`;
- `slice:<slice-id>`;
- current lifecycle label, such as `awaiting-human`.

Optional labels:

- `ontology-review`;
- `domain-escalation`;
- `changes-requested`;
- `approved-for-merge`.

## Required Review Content

The PR or discussion must include:

- slice id and branch;
- source references fetched through Sefaria MCP;
- links to source fetch logs;
- legal claim table;
- encoded XLOG rules and formulas;
- ontology grounding decisions with top-k evidence;
- validation scenarios and expected outputs;
- command outputs and validation report;
- full evidence manifest link;
- explicit reviewer checklist;
- verdict schema.

Use:

- [templates/pr-template.md](templates/pr-template.md)
- [templates/discussion-template.md](templates/discussion-template.md)

## Verdict Schema

Human reviewers must provide one of:

```yaml
human_verdict:
  slice_id: "<slice-id>"
  commit: "<commit-sha-or-latest>"
  verdict: approved
  reviewer: "<name-or-handle>"
  reviewed_at: "<iso8601>"
  notes: "<optional>"
```

Allowed verdicts:

- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`

The monitor may parse the verdict from a PR comment, discussion comment, or
committed `human-verdict.yaml` artifact.

## Non-Blocking Automation

The encoding agent does not wait for a human reply.

After opening the review artifact, it must:

1. verify commentary source-chain expansion and second-pass re-encoding gates
   passed;
2. update the goal ledger to `awaiting_human`;
3. add the artifact URL;
4. schedule or rely on the review monitor;
5. select the next eligible slice.

A first-pass Shulchan-Arukh-only encoding must not enter `awaiting_human`.
Commentaries and upstream sources may add semantics, authority worlds, and
rules, so every seif requires the second-pass re-encoding evidence before human
review is requested.

The review monitor must run:

- at the start of each agent cycle;
- after opening any new review artifact;
- on the configured schedule in automation;
- before selecting a slice if there are approved pending reviews.

## Monitor Actions

For `approved`:

1. verify the verdict applies to the current commit;
2. rerun all validation gates;
3. update state to `human_approved`;
4. proceed to merge validation.

For `changes_requested`:

1. update state to `human_changes_requested`;
2. create a new encoding iteration on the same branch or a follow-up branch;
3. refresh source, grounding, scenarios, and validation evidence as needed;
4. request re-review.

For `rejected`:

1. update state to `rejected`;
2. record the reason;
3. close or supersede the branch without merging.

For `domain_escalation_required`:

1. update state to `domain_escalation_required`;
2. preserve the evidence package;
3. stop encoding that slice until a domain answer exists;
4. continue encoding other slices.

## Merge Rules

Merge automation must reject the branch if:

- no human approval exists;
- the approval is stale relative to semantic code changes;
- validation gates have not been rerun after approval;
- branch scope includes unrelated slices;
- evidence links are missing or point to stale files.

Human approval is necessary but not sufficient. Green machine validation and
scope verification are also required.
