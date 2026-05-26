# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_7`
- Branch: `encode/smicha86/u02/yd-91/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:7` | `xlog/evidence/smicha86/u02/yd_91/seif_7/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_7_raw_meat_salt_degree_distinction`, `claim_yd_91_7_hot_roast_into_salted_food_kelipah`, `claim_yd_91_7_hot_roast_cracks_spices_entirely_forbidden`, `claim_yd_91_7_rema_baked_cooked_extension`, `claim_yd_91_7_rema_cold_stringency_without_great_loss` |
| `Shulchan Arukh, Yoreh De'ah 91:7` | `xlog/evidence/smicha86/u02/yd_91/seif_7/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:7` | `xlog/evidence/smicha86/u02/yd_91/seif_7/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_7_raw_meat_salt_degree_distinction` | `YD 91:7` | Salting-degree distinctions apply to raw meat. | boundary | no |
| `claim_yd_91_7_hot_roast_into_salted_food_kelipah` | `YD 91:7` | Hot roast that falls into salted food requires kelipah even if the salt level is edible. | rule | no |
| `claim_yd_91_7_hot_roast_cracks_spices_entirely_forbidden` | `YD 91:7` | Hot roast with cracks or spices is entirely forbidden. | rule | no |
| `claim_yd_91_7_rema_baked_cooked_extension` | `YD 91:7` | Rema extends the same law to baked and cooked foods. | rule | no |
| `claim_yd_91_7_rema_cold_stringency_without_great_loss` | `YD 91:7` | Rema records a cold-food stringency to follow when there is no great loss. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_7/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Hot roast kelipah and cracks/spices entire-forbidden outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Raw-meat salting boundary and no cold stringency in great-loss case. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Baked/cooked extension and no-great-loss cold stringency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Cold stringency applies only at the no-great-loss boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_7/explain/*.json`
- Regression evidence: 31 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u02/yd_91/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_7"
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
