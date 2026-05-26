# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_5`
- Branch: `encode/smicha86/u04/yd-94/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:5` | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:5` | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:5` | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_5_new_pot_two_ben_yomo_spoons_without_sixty_restricted` | `YD 94:5` | A new pot with dairy then meat ben-yomo spoons and no sixty may not be used for meat or milk. | new_pot_two_spoon_restriction | no |
| `claim_yd_94_5_new_pot_other_foods_permitted` | `YD 94:5` | Other foods may be cooked in that pot because it was new. | new_pot_other_food_permission | no |
| `claim_yd_94_5_rema_bedieved_meat_or_milk_permitted_nat_bar_nat` | `YD 94:5` | Rema permits meat or milk cooked there after the fact because the taste is nat bar nat. | bedieved_nat_bar_nat_permission | no |
| `claim_yd_94_5_rema_one_ben_yomo_or_sixty_everything_permitted` | `YD 94:5` | In the vegetable/water pot case, one ben-yomo utensil or sixty makes everything permitted by law. | one_ben_yomo_or_sixty_permission | no |
| `claim_yd_94_5_rema_custom_food_follows_ben_yomo_utensil` | `YD 94:5` | The custom is to eat the food as the type of the ben-yomo utensil. | custom_food_status_stringency | no |
| `claim_yd_94_5_rema_custom_non_ben_yomo_utensil_forbidden` | `YD 94:5` | The custom is to forbid the non-ben-yomo utensil. | custom_non_ben_yomo_utensil_stringency | no |
| `claim_yd_94_5_rema_custom_only_stringency_law_permits_all` | `YD 94:5` | The custom is only a stringency because by law all of these cases are permitted. | custom_stringency_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | New pot with dairy then meat ben-yomo spoons and no sixty emits the meat/milk restriction and other-food permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | One spoon insertion does not emit the two-spoon new-pot outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema's bedieved nat-bar-nat permission and custom stringency over a permitted legal baseline are encoded. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The custom stringency is not modeled as an authority conflict; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_5/explain/*.json`
- Regression evidence: 47 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_5"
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
