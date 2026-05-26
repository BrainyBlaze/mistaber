# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_5`
- Branch: `encode/smicha86/u02/yd-91/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:5` | `xlog/evidence/smicha86/u02/yd_91/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_5_salted_inedible_status_boundaries`, `claim_yd_91_5_salted_contact_transfer_and_peeling`, `claim_yd_91_5_rema_wet_dry_absorption_boundaries`, `claim_yd_91_5_rema_meat_brine_hot_vessel_rules` |
| `Shulchan Arukh, Yoreh De'ah 91:5` | `xlog/evidence/smicha86/u02/yd_91/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:5` | `xlog/evidence/smicha86/u02/yd_91/seif_5/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_5_salted_inedible_status_boundaries` | `YD 91:5` | Pot-level salting is hot until rinsed, insufficient salting is cold, and Rema adds one-sided salting and limited leniency boundaries. | rule | no |
| `claim_yd_91_5_salted_contact_transfer_and_peeling` | `YD 91:5` | Travel salting remains hot until soaking; salted contact rules determine peeling/rinsing for salted and unsalted items. | rule | no |
| `claim_yd_91_5_rema_wet_dry_absorption_boundaries` | `YD 91:5` | Rema distinguishes liquid/slightly moist absorption from completely dry and dry-contact rinsing cases. | boundary | no |
| `claim_yd_91_5_rema_meat_brine_hot_vessel_rules` | `YD 91:5` | Meat brine is hot and has cheese and vessel consequences including hagalah, breaking, or local scraping. | rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_5.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_5/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Salted-as-hot and travel salting status boundaries. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Insufficient salting and both-dry rinsing boundaries. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Both-salted and one-salted contact peeling/rinsing rules. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema wet/dry absorption and meat-brine vessel rules. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_5/explain/*.json`
- Regression evidence: 29 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u02/yd_91/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_5"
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
