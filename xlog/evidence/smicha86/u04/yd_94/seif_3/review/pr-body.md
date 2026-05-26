# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_3`
- Branch: `encode/smicha86/u04/yd-94/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:3` | `xlog/evidence/smicha86/u04/yd_94/seif_3/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:3` | `xlog/evidence/smicha86/u04/yd_94/seif_3/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:3` | `xlog/evidence/smicha86/u04/yd_94/seif_3/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_3_sixty_permits_pot_and_food` | `YD 94:3` | If there is sixty against the spoon, the pot and food are permitted. | sixty_nullification_permission | no |
| `claim_yd_94_3_spoon_forbidden_for_meat_or_milk` | `YD 94:3` | The spoon remains forbidden for meat or milk because it absorbed meat and milk. | absorbed_meat_milk_spoon_prohibition | no |
| `claim_yd_94_3_reused_ben_yomo_spoon_forbids_after_fact` | `YD 94:3` | If that spoon is reinserted into meat or milk while ben-yomo, it forbids after the fact. | ben_yomo_reuse_forbids | no |
| `claim_yd_94_3_without_sixty_all_forbidden_in_benefit` | `YD 94:3` | Without sixty, everything is forbidden in benefit. | no_sixty_benefit_prohibition | no |
| `claim_yd_94_3_without_sixty_pot_forbidden_in_benefit` | `YD 94:3` | In the no-sixty case, even the pot is forbidden in benefit. | no_sixty_pot_benefit_prohibition | no |
| `claim_yd_94_3_fruit_or_cold_permitted_in_pot` | `YD 94:3` | Fruit or cold food may be placed in the pot because there is no benefit from the prohibited body. | cold_food_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_3.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_3/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Sixty against the spoon permits the pot and food while the spoon remains forbidden for meat or milk. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | No-sixty emits forbidden-benefit outcomes and rejects the sixty-based permission outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Ben-yomo reuse forbids after the fact; cold or fruit use is permitted in the forbidden-benefit pot context. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No authority dispute is encoded for this seif; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_3/explain/*.json`
- Regression evidence: 45 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_3"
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
