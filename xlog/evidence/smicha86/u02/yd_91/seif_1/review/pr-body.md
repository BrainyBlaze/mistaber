# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_1`
- Branch: `encode/smicha86/u02/yd-91/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:1` | `xlog/evidence/smicha86/u02/yd_91/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_1_meat_cheese_contact_requires_washing`, `claim_yd_91_1_same_towel_wrapping_permitted_no_contact_concern` |
| `Shulchan Arukh, Yoreh De'ah 91:1` | `xlog/evidence/smicha86/u02/yd_91/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:1` | `xlog/evidence/smicha86/u02/yd_91/seif_1/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_1_meat_cheese_contact_requires_washing` | `YD 91:1` | Meat and cheese that touched each other are permitted, but the place of contact must be washed. | rule | no |
| `claim_yd_91_1_same_towel_wrapping_permitted_no_contact_concern` | `YD 91:1` | It is permitted to wrap meat and cheese in one towel, and possible future contact is not feared. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_1.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_1/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cold meat and cheese that touched are permitted after washing the contact place. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Actual meat-cheese contact that has not been washed requires washing and does not receive the after-washing permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Meat and cheese may be wrapped in one towel because possible future contact is not feared. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Same-towel wrapping remains permitted; if actual contact happens, washing the contact place is the required response. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_1/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_12/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_13/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_91/seif_1/regression/yd_105_seif_14/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_1"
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
