# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s93_seif_1`
- Branch: `encode/smicha86/u03/yd-93/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_93/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 93:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 93:1` | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_93_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 93:1` | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 93:1` | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_93_1_meat_pot_not_for_milk` | `YD 93:1` | A pot used for meat may not be used to cook milk. | initial_utensil_prohibition | no |
| `claim_yd_93_1_within_24h_milk_cooked_forbidden_by_taste` | `YD 93:1` | Milk cooked in the meat pot within twenty-four hours is forbidden by taste. | ben_yomo_absorbed_taste_rule | no |
| `claim_yd_93_1_rema_measure_against_entire_pot` | `YD 93:1` | Rema measures against the entire pot. | measurement_gloss | no |
| `claim_yd_93_1_after_24h_food_permitted_bad_taste` | `YD 93:1` | After twenty-four hours, detrimental taste permits the cooked food. | non_ben_yomo_food_permission | no |
| `claim_yd_93_1_after_24h_pot_forbidden_for_meat_or_milk` | `YD 93:1` | The pot remains forbidden for cooking meat or milk. | utensil_reuse_restriction | no |
| `claim_yd_93_1_rema_other_foods_permitted` | `YD 93:1` | Rema permits other foods in the pot. | other_food_permission | no |
| `claim_yd_93_1_lid_same_as_pot` | `YD 93:1` | A pot lid follows the pot rule. | lid_equivalence_rule | no |
| `claim_yd_93_1_lid_non_ben_yomo_custom_stringency` | `YD 93:1` | Non-ben-yomo lids are treated stringently by custom. | custom_stringency | no |
| `claim_yd_93_1_non_ben_yomo_lid_need_loss_leniency` | `YD 93:1` | Need, Shabbat, or loss permits a non-ben-yomo lid like the pot itself. | custom_stringency_exception | no |
| `claim_yd_93_1_hot_meat_lid_on_dairy_pot_both_hot_forbids_both_with_food` | `YD 93:1` | Hot meat lid on hot dairy pot with food forbids both. | hot_lid_transfer_rule | no |
| `claim_yd_93_1_cold_lid_hot_pot_sweat_forbids_both_lower_dominates` | `YD 93:1` | Cold lid on hot pot with sweat forbids both because the lower item dominates. | lower_dominates_steam_rule | no |
| `claim_yd_93_1_hot_lid_cold_pot_permits_with_kelipah` | `YD 93:1` | Hot lid on cold pot permits all, with kelipah for food when possible. | hot_upper_cold_lower_boundary | no |
| `claim_yd_93_1_empty_pot_lid_contact_permitted` | `YD 93:1` | If no food is in the pot, everything is permitted like two pots touching. | empty_pot_contact_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1.xlog`
- `xlog/scenarios/smicha86/u03/yd_93/seif_1/*.xlog`
- `xlog/evidence/smicha86/u03/yd_93/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Within-24-hours meat-pot/dairy cooking prohibition and whole-pot measure. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Non-ben-yomo food permission with pot restriction and other-food permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Lid equivalence, custom stringency, need/loss leniency, hot/cold transfer, kelipah, and empty-pot cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_93/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_93/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_93/seif_1/explain/*.json`
- Regression evidence: 42 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_93/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_93/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s93_seif_1"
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
