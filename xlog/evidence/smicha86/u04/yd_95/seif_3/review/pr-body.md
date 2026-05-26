# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_3`
- Branch: `encode/smicha86/u04/yd-95/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95:3` | `xlog/evidence/smicha86/u04/yd_95/seif_3/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_95_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:3` | `xlog/evidence/smicha86/u04/yd_95/seif_3/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 95:3` | `xlog/evidence/smicha86/u04/yd_95/seif_3/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_3_clean_meat_dishes_in_dairy_boiler_permitted_nat_bar_nat` | `YD 95:3` | Clean meat dishes washed in a dairy boiler with yad-soledet water are permitted, even when both are ben yomo, due to nat bar nat. | mechaber_clean_vessel_washing_nat_bar_nat_permission | no |
| `claim_yd_95_3_attached_fat_requires_sixty_in_water` | `YD 95:3` | If fat is attached, the water needs sixty against the actual fat. | attached_fat_sixty_requirement | no |
| `claim_yd_95_3_rema_one_not_ben_yomo_vessel_permitted_water_forbidden_lchatchila` | `YD 95:3` | Under Rema's stricter custom, one not-ben-yomo vessel permits the vessels while the water is forbidden lchatchila. | rema_one_not_ben_yomo_vessel_permission_water_stringency | no |
| `claim_yd_95_3_rema_both_ben_yomo_together_kli_rishon_forbidden` | `YD 95:3` | If both vessels are ben yomo and washed together in a first vessel, everything is forbidden by custom. | rema_both_ben_yomo_kli_rishon_prohibition | no |
| `claim_yd_95_3_rema_sequential_or_kli_sheni_washing_permitted` | `YD 95:3` | Sequential washing or joint washing in a second vessel permits everything. | rema_sequential_or_second_vessel_boundary_permission | no |
| `claim_yd_95_3_rema_meat_kli_rishon_poured_on_dairy_vessel_forbids_ben_yomo` | `YD 95:3` | Pouring from a meat first vessel onto a ben-yomo dairy vessel forbids it. | rema_meat_first_vessel_irui_prohibition | no |
| `claim_yd_95_3_rema_neutral_boiling_irui_on_meat_and_dairy_vessels_permitted` | `YD 95:3` | Neutral boiling water poured on meat and dairy vessels together permits all, even with attached fat. | rema_neutral_irui_boundary_permission | no |
| `claim_yd_95_3_found_dairy_dish_among_meat_dishes_no_forbidden_washing_concern` | `YD 95:3` | A dairy dish found among meat dishes does not create concern that they were washed together in a forbidden manner. | rema_found_dish_no_washing_concern_presumption | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_3.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_3/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Clean meat dishes in a dairy boiler emit Mechaber's nat-bar-nat permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Rema custom emits prohibition for both-ben-yomo vessels washed together in a first vessel. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Second-vessel washing and neutral-water pouring boundaries emit permissions. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber permission and Rema custom prohibition are represented as an authority dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_3/explain/*.json`
- Regression evidence: 54 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_3"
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
