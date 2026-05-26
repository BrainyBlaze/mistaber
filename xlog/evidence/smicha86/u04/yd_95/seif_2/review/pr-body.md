# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_2`
- Branch: `encode/smicha86/u04/yd-95/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95:2` | `xlog/evidence/smicha86/u04/yd_95/seif_2/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_95_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:2` | `xlog/evidence/smicha86/u04/yd_95/seif_2/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 95:2` | `xlog/evidence/smicha86/u04/yd_95/seif_2/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_2_dairy_pot_egg_permitted_in_chicken` | `YD 95:2` | Egg cooked in water in a dairy vessel may be placed into chicken even lchatchila. | dairy_pot_egg_chicken_permission | no |
| `claim_yd_95_2_meat_pot_egg_forbidden_with_kutach` | `YD 95:2` | Egg cooked with meat, even in its shell, may not be eaten with kutach. | meat_pot_egg_kutach_prohibition | no |
| `claim_yd_95_2_custom_cooked_or_roasted_nat_bar_nat_lchatchila_forbidden` | `YD 95:2` | Rema records the custom to prohibit cooked or roasted nat bar nat with the opposite food lchatchila. | rema_custom_lchatchila_stringency | no |
| `claim_yd_95_2_custom_cooked_or_roasted_nat_bar_nat_bedieved_permitted` | `YD 95:2` | Rema records after-the-fact permission for cooked or roasted nat bar nat. | rema_custom_bedieved_permission | no |
| `claim_yd_95_2_opposite_vessel_placement_permitted` | `YD 95:2` | Placing the food into opposite-type vessels is permitted lchatchila. | opposite_vessel_placement_permission | no |
| `claim_yd_95_2_only_placed_on_meat_vessel_permitted_with_milk` | `YD 95:2` | Food only placed on a meat vessel and not cooked or roasted there may be eaten with milk. | only_placed_on_vessel_opposite_food_permission | no |
| `claim_yd_95_2_not_ben_yomo_vessel_permitted_with_opposite_food` | `YD 95:2` | Food cooked or roasted in a not-ben-yomo vessel is customarily permitted with the opposite food lchatchila when not sharp. | not_ben_yomo_nat_bar_nat_permission | no |
| `claim_yd_95_2_sharp_food_absorbed_meat_forbidden_until_sixty` | `YD 95:2` | Sharp food with absorbed meat taste is forbidden with milk until sixty against the absorbed meat. | sharp_food_absorbed_meat_sixty_requirement | no |
| `claim_yd_95_2_minor_spice_not_sharp_food` | `YD 95:2` | A little spice does not make food sharp; it must be wholly or mostly sharp. | minor_spice_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_2.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Dairy-pot egg emits permission to place into chicken. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Meat-pot egg, even in shell, emits forbidden-with-kutach outcome and not the dairy-pot permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Sharp-food sixty boundary and minor-spice/not-ben-yomo boundary emit the expected outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Lchatchila prohibition and bedieved permission are condition-distinguished, with no conflict rows. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_2/explain/*.json`
- Regression evidence: 53 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_2"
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
