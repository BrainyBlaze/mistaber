# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_13`
- Branch: `encode/smicha86/u02/yd-105/seif-13`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_13/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:13`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:13` | `xlog/evidence/smicha86/u02/yd_105/seif_13/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_13_salt_spice_meat_bowl_to_milk_permitted`, `claim_yd_105_13_dry_food_clean_issur_vessel_no_absorption`, `claim_yd_105_13_lchatchila_stringency_praiseworthy` |
| `Shulchan Arukh, Yoreh De'ah 105:13` | `xlog/evidence/smicha86/u02/yd_105/seif_13/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:13` | `xlog/evidence/smicha86/u02/yd_105/seif_13/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_13_salt_spice_meat_bowl_to_milk_permitted` | `YD 105:13` | Salt or spices in a meat bowl may be placed into milk. | rule | no |
| `claim_yd_105_13_dry_food_clean_issur_vessel_no_absorption` | `YD 105:13` | Dry permitted food in a clean forbidden vessel is permitted because dry food does not absorb from the vessel when no forbidden substance is attached. | extension | no |
| `claim_yd_105_13_lchatchila_stringency_praiseworthy` | `YD 105:13` | One who is stringent initially in the dry-vessel case is praiseworthy. | authority_custom | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_13/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_13/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Salt or spices in a meat bowl may be placed into milk. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Dirty or attached-issur forbidden vessels do not receive the clean dry-vessel permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Dry food in a clean forbidden vessel with no attached issur is permitted and does not absorb from the vessel. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The lchatchila stringency is praiseworthy while the clean dry-vessel permission remains represented. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_13/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_13/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_13/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_13/regression/yd_105_seif_12/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_13/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_13"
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
