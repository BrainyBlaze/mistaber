# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_12`
- Branch: `encode/smicha86/u02/yd-105/seif-12`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_12/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:12`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:12` | `xlog/evidence/smicha86/u02/yd_105/seif_12/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_12_cheese_in_gentile_molds_permitted`, `claim_yd_105_12_bedieved_salted_heter_in_issur_vessel_permitted`, `claim_yd_105_12_lchatchila_forbidden_vessel_salting_forbidden` |
| `Shulchan Arukh, Yoreh De'ah 105:12` | `xlog/evidence/smicha86/u02/yd_105/seif_12/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:12` | `xlog/evidence/smicha86/u02/yd_105/seif_12/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_12_cheese_in_gentile_molds_permitted` | `YD 105:12` | Cheese made in gentile molds is permitted even when salted in them. | rule | no |
| `claim_yd_105_12_bedieved_salted_heter_in_issur_vessel_permitted` | `YD 105:12` | Post-facto heter salted in a forbidden vessel is permitted, even nonperforated, because salting does not extract absorbed issur. | exception | no |
| `claim_yd_105_12_lchatchila_forbidden_vessel_salting_forbidden` | `YD 105:12` | Initially salting permitted food in a forbidden vessel is prohibited. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_12.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_12/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_12/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_12.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cheese salted in gentile molds is permitted. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Initial salting in a forbidden vessel is prohibited and does not receive the bedieved permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Post-facto salting in a nonperforated forbidden vessel is permitted because salting does not extract absorbed issur. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The bedieved permission is represented as an exception to the initial-use prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_12/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_12/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_12/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_12/regression/yd_105_seif_11/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_12/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_12"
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
