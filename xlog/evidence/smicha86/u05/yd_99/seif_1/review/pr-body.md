# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s99_seif_1`
- Branch: `encode/smicha86/u05/yd-99/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_99/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 99:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 99` | `xlog/evidence/smicha86/u05/yd_99/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_99_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 99:1` | `xlog/evidence/smicha86/u05/yd_99/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 99:1` | `xlog/evidence/smicha86/u05/yd_99/seif_1/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_99_1_forbidden_bones_join_heter` | `YD 99:1` | Forbidden bones in a neveilah piece join the permitted food to nullify the prohibition. | forbidden_bones_join_heter_for_nullification | no |
| `claim_yd_99_1_permitted_bones_join_heter` | `YD 99:1` | Permitted bones join with the permitted food. | permitted_bones_join_heter_for_nullification | no |
| `claim_yd_99_1_forbidden_marrow_joins_issur` | `YD 99:1` | Marrow inside forbidden bones joins the prohibited side. | forbidden_marrow_joins_issur | no |
| `claim_yd_99_1_pot_body_joins_neither` | `YD 99:1` | The pot body joins neither the prohibited side nor the permitted side. | pot_body_excluded_from_nullification_count | no |
| `claim_yd_99_1_rema_stringent_forbidden_bones_not_join` | `YD 99:1` | Rema records a stringent view not to count forbidden bones with heter. | rema_records_stringent_forbidden_bones_exclusion | no |
| `claim_yd_99_1_rema_loss_rely_lenient_forbidden_bones_join` | `YD 99:1` | In significant loss, Rema allows reliance on the lenient view and says it is primary. | rema_loss_context_reliance_on_lenient_bone_counting | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_1.xlog`
- `xlog/scenarios/smicha86/u05/yd_99/seif_1/*.xlog`
- `xlog/evidence/smicha86/u05/yd_99/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Mechaber's bone, marrow, and pot-body count rules plus Rema's loss-context leniency produce the source outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing relevant categories do not trigger this seif's outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | A case with forbidden bone shell and marrow yields separate heter and issur counting outcomes; pot body remains excluded; loss context activates Rema's leniency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's recorded stringent view is limited by his loss-context reliance on the lenient view. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_99/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_99/seif_1/explain/*.json`
- Regression evidence: 76 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_99/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_99/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s99_seif_1"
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
