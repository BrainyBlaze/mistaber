# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_4`
- Branch: `encode/smicha86/u04/yd-94/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:4` | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:4` | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:4` | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_4_non_ben_yomo_pot_and_food_permitted` | `YD 94:4` | If the spoon is not ben-yomo, the pot and food are permitted. | non_ben_yomo_permission | no |
| `claim_yd_94_4_spoon_initially_forbidden_for_meat_or_milk` | `YD 94:4` | The spoon is initially forbidden for use with meat or milk. | initial_spoon_reuse_prohibition | no |
| `claim_yd_94_4_non_ben_yomo_spoon_does_not_forbid_after_fact` | `YD 94:4` | After the fact, the non-ben-yomo spoon does not forbid later food into which it was inserted. | non_ben_yomo_after_fact_leniency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_4/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Non-ben-yomo spoon permits the pot and food while the spoon remains initially forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ben-yomo spoon does not receive the non-ben-yomo permission or after-fact leniency outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-ben-yomo spoon reused after the fact remains initially forbidden but does not forbid the food. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No authority dispute is encoded for this seif; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_4/explain/*.json`
- Regression evidence: 46 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_4"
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
