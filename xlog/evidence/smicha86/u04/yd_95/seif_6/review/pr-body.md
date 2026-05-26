# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_6`
- Branch: `encode/smicha86/u04/yd-95/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95` | `xlog/evidence/smicha86/u04/yd_95/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP for the siman | all `claim_yd_95_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:6` | `xlog/evidence/smicha86/u04/yd_95/seif_6/sources/seif-text.json` | Segment 6 derived from the siman-level Sefaria MCP artifact; no new MCP tool was exposed in this session | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_6_mechaber_meat_jug_next_to_milk_jug_in_box_permitted` | `YD 95:6` | It is permitted to put a meat jug in a box next to a milk jug. | meat_milk_jug_box_permission | no |
| `claim_yd_95_6_rema_lchatchila_stringency_for_meat_milk_jugs` | `YD 95:6` | Some are stringent initially about placing meat and milk jugs together. | rema_lchatchila_stringency | no |
| `claim_yd_95_6_rema_caution_limited_to_unnecessary_cases` | `YD 95:6` | Rema's initial caution applies where the placement is not needed. | unnecessary_case_caution_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_6.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_6/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_6/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Meat and milk jugs may be adjacent in a box. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Unnecessary initial placement emits Rema's caution alongside Mechaber's base permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Needed storage is outside the unnecessary-case caution. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber permission and Rema initial caution are represented as a lchatchila stringency. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_6/explain/*.json`
- Regression evidence: 57 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_6"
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
