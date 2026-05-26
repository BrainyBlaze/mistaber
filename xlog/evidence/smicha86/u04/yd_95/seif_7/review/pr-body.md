# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_7`
- Branch: `encode/smicha86/u04/yd-95/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95` | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP for the siman | all `claim_yd_95_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:7` | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/seif-text.json` | Segment 7 derived from the siman-level Sefaria MCP artifact; no new MCP tool was exposed in this session | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_7_mechaber_salt_from_meat_bowl_into_milk_permitted` | `YD 95:7` | Salt that was in a meat bowl may be put into milk. | salt_from_meat_bowl_milk_permission | no |
| `claim_yd_95_7_rema_stringency_for_salt_from_meat_bowl_praiseworthy` | `YD 95:7` | One who is stringent about this salt case is praiseworthy. | rema_praiseworthy_stringency | no |
| `claim_yd_95_7_rema_stringency_is_lchatchila` | `YD 95:7` | The stringent view is an initial-practice stringency. | rema_lchatchila_stringency_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_7.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_7/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Salt from a meat bowl may be put into milk. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Salt not from a meat bowl produces no YD 95:7 meat-bowl conclusion. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | After-fact context keeps Mechaber permission without Rema lchatchila stringency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber permission and Rema initial stringency are represented as a lchatchila stringency. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_7/explain/*.json`
- Regression evidence: 58 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_7"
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
