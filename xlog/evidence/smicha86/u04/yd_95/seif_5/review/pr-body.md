# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_5`
- Branch: `encode/smicha86/u04/yd-95/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95` | `xlog/evidence/smicha86/u04/yd_95/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP for the siman | all `claim_yd_95_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:5` | `xlog/evidence/smicha86/u04/yd_95/seif_5/sources/seif-text.json` | Segment 5 derived from the siman-level Sefaria MCP artifact; no new MCP tool was exposed in this session | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_5_kutach_not_placed_next_to_salt` | `YD 95:5` | One may not place a vessel containing kutach next to a vessel containing salt. | kutach_salt_lchatchila_separation | no |
| `claim_yd_95_5_kutach_may_be_placed_next_to_vinegar` | `YD 95:5` | It is permitted to place a vessel containing kutach next to a vessel containing vinegar. | kutach_vinegar_placement_permission | no |
| `claim_yd_95_5_rema_uncovered_vessels_boundary` | `YD 95:5` | Rema limits the kutach-next-to-salt concern to uncovered vessels. | uncovered_vessels_boundary | no |
| `claim_yd_95_5_after_fact_kutach_salt_permitted_no_fall_concern` | `YD 95:5` | If kutach and salt vessels were placed together after the fact, the result is permitted because we do not suspect kutach fell into the salt. | after_fact_no_fall_concern | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_5.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Kutach may be placed next to vinegar. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Uncovered adjacent kutach and salt vessels produce the initial placement restriction. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Covered vessels are outside the Rema uncovered-vessels concern. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | After-fact kutach-salt placement is an exception to the initial restriction, not a conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_5/explain/*.json`
- Regression evidence: 56 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP or an explicitly logged derivative of a Sefaria MCP artifact.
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
  slice_id: "smicha86_u04_s95_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`
