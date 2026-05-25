# Mistaber XLOG Human Validation PR

## Slice

- Slice id:
- Branch:
- Commit for review:
- Lifecycle state: `awaiting_human`
- Related discussion:
- Evidence manifest:

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents the cited
source material. Approval is semantic approval of the law encoding at the commit
listed above; merge still requires machine validation after approval.

## Sources

All source material must be fetched through Sefaria MCP.

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
|  |  |  |  |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/...`
- `xlog/scenarios/...`
- `xlog/evidence/...`

Public predicates used:

| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
|  |  |  |  |  |

Encoded formulas and rules:

```xlog
# Paste or link only the relevant reviewed rule bodies here.
```

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/<slice-id>/grounding-ledger.yaml`

Top-k summary:

| Proposed intent | Selected canonical predicate | Score | Decision |
| --- | --- | ---: | --- |
|  |  |  |  |

New public ontology deltas:

- None, or list reviewed proposals.

## Validation Scenarios

| Scenario | Purpose | Expected output | Run evidence |
| --- | --- | --- | --- |
| positive | Law applies |  |  |
| negative | Law does not apply |  |  |
| boundary | Edge condition |  |  |
| conflict | Authority or claim conflict |  |  |
| provenance | Source trace |  |  |

## Machine Validation Evidence

- Validation report:
- `xlog run` transcripts:
- `xlog explain` evidence:
- Regression evidence:
- Final artifact manifest:

## Reviewer Checklist

- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "<slice-id>"
  commit: "<commit-sha-or-latest>"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
  notes: ""
```

Allowed verdicts:

- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`

