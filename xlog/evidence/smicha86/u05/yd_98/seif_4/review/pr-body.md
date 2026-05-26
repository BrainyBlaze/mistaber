# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_4`
- Branch: `encode/smicha86/u05/yd-98/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:4` | `xlog/evidence/smicha86/u05/yd_98/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:4` | `xlog/evidence/smicha86/u05/yd_98/seif_4/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_4_cooked_issur_requires_sixty_against_whole` | `YD 98:4` | Cooked forbidden/permitted mixture requires sixty against the whole forbidden item. | whole_issur_measurement | no |
| `claim_yd_98_4_ben_yomo_pot_requires_sixty_against_whole_pot` | `YD 98:4` | Ben-yomo forbidden pot requires sixty against the whole pot. | ben_yomo_pot_measurement | no |
| `claim_yd_98_4_forbidden_spoon_requires_sixty_against_inserted_part` | `YD 98:4` | Forbidden spoon inserted into permitted food requires sixty against the inserted part. | inserted_spoon_measurement | no |
| `claim_yd_98_4_material_does_not_reduce_fire_absorption_measure` | `YD 98:4` | Earthenware, wood, and metal do not reduce fire-absorption measurement. | material_boundary | no |
| `claim_yd_98_4_rema_salting_absorption_only_kdei_klipah` | `YD 98:4` | Rema limits salting absorption to kdei klipah. | salting_absorption_boundary | no |
| `claim_yd_98_4_rema_practice_follows_inserted_part_for_metal_spoon` | `YD 98:4` | Rema records practice against the whole-metal-spoon stringency. | metal_spoon_practice_boundary | no |
| `claim_yd_98_4_recognizable_issur_must_be_removed_after_bitul` | `YD 98:4` | Recognizable forbidden matter must be removed after bitul in sixty. | recognizable_issur_removal | no |
| `claim_yd_98_4_removable_fat_treated_as_recognizable` | `YD 98:4` | Removable forbidden fat is treated as recognizable and removed. | removable_fat_removal | no |
| `claim_yd_98_4_removed_issur_falling_again_requires_new_sixty` | `YD 98:4` | Removed issur falling into another pot requires a new sixty measure. | repeated_new_pot_nullification | no |
| `claim_yd_98_4_same_pot_repeat_fall_requires_one_sixty` | `YD 98:4` | Same issur falling twice into the original pot requires only one sixty measure. | same_pot_repetition_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_4.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_4/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Core measurement rules for cooked issur, ben-yomo pot, inserted spoon, and utensil material. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Non-ben-yomo and salting cases do not trigger the whole-pot fire-absorption rule. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema salting boundary and removal rules for recognizable/removable issur. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Metal spoon stringency versus Rema practice; new-pot versus same-pot repetition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_4/explain/*.json`
- Regression evidence: 70 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_4"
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
