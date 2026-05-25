# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_14`
- Branch: `encode/smicha86/u02/yd-105/seif-14`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_14/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:14`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:14` | `xlog/evidence/smicha86/u02/yd_105/seif_14/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_14_blood_absorbed_salt_permitted_with_sixty`, `claim_yd_105_14_unwashed_salted_meat_permitted_with_sixty`, `claim_yd_105_14_rema_absorbed_salt_not_self_forbidden` |
| `Shulchan Arukh, Yoreh De'ah 105:14` | `xlog/evidence/smicha86/u02/yd_105/seif_14/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:14` | `xlog/evidence/smicha86/u02/yd_105/seif_14/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_14_blood_absorbed_salt_permitted_with_sixty` | `YD 105:14` | Blood-absorbed salt placed in a pot is permitted when there is sixty against the salt. | rule | no |
| `claim_yd_105_14_unwashed_salted_meat_permitted_with_sixty` | `YD 105:14` | Unwashed salted meat placed in a pot is permitted when there is sixty against the salt. | boundary | no |
| `claim_yd_105_14_rema_absorbed_salt_not_self_forbidden` | `YD 105:14` | Rema permits despite salt taste because the salt is forbidden due to absorbed blood, not in itself, and does not extend prohibition beyond the original blood. | rationale | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_14/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_14/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Blood-absorbed salt placed in a pot is permitted when there is sixty against the salt. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Blood-absorbed salt without sixty against the salt does not receive the sixty-based permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Unwashed salted meat placed in a pot is permitted when there is sixty against the salt. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema permits despite salt taste because absorbed-prohibition salt is not forbidden in itself and does not extend beyond the original blood prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_14/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_14/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_14/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_12/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_14/regression/yd_105_seif_13/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_14/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_14"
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
