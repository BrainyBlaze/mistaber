# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s99_seif_2`
- Branch: `encode/smicha86/u05/yd-99/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_99/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 99:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 99` | `xlog/evidence/smicha86/u05/yd_99/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_99_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 99:2` | `xlog/evidence/smicha86/u05/yd_99/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 99:2` | `xlog/evidence/smicha86/u05/yd_99/seif_2/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_99_2_raw_neveilah_bones_join_heter` | `YD 99:2` | Forbidden bones join the permitted food only when the neveilah piece fell in raw. | raw_neveilah_bones_join_heter_condition | no |
| `claim_yd_99_2_cooked_neveilah_bones_join_issur` | `YD 99:2` | If the neveilah piece was cooked first alone, its bones join the issur because they absorbed neveilah meat. | cooked_neveilah_bones_join_issur_due_absorption | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_2.xlog`
- `xlog/scenarios/smicha86/u05/yd_99/seif_2/*.xlog`
- `xlog/evidence/smicha86/u05/yd_99/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Raw neveilah bones count with heter, while previously cooked-alone bones count with issur due absorption. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing forbidden bones, heter-pot context, absorption, or prior cooking prevents this seif's outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Raw status remains the heter-count trigger; prior cooking alone plus absorption remains the issur-count trigger. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The raw versus previously cooked distinction is factual, not an authority dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_99/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_99/seif_2/explain/*.json`
- Regression evidence: 77 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_99/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_99/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s99_seif_2"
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
