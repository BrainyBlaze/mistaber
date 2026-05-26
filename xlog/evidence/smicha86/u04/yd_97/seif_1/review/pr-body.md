# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_1`
- Branch: `encode/smicha86/u04/yd-97/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_97_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 97:1` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 97:1` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_97_1_milk_kneaded_bread_forbidden_even_alone` | `YD 97:1` | Ordinary bread kneaded with milk is forbidden even when eaten alone. | milk_kneaded_bread_prohibition | no |
| `claim_yd_97_1_small_one_meal_milk_bread_permitted` | `YD 97:1` | Milk-kneaded bread made in a one-meal amount is permitted. | one_meal_quantity_exception | no |
| `claim_yd_97_1_distinct_shape_milk_bread_permitted` | `YD 97:1` | Milk-kneaded bread with a distinct recognizable shape is permitted. | distinct_shape_exception | no |
| `claim_yd_97_1_tail_fat_smeared_oven_bread_same_as_milk_kneaded` | `YD 97:1` | Bread baked in a tail-fat-smeared oven follows the same rule as milk-kneaded bread. | meat_fat_oven_bread_same_rule | no |
| `claim_yd_97_1_rema_shavuot_milk_and_shabbat_fat_bread_permitted` | `YD 97:1` | Rema permits Shavuot milk bread and Sabbath fat bread when treated as small and distinctly shaped. | rema_festival_and_sabbath_custom_exception | no |
| `claim_yd_97_1_rema_pastry_permitted_but_adjacent_bread_forbidden_if_fat_leaks_under` | `YD 97:1` | Rema permits meat pastries themselves but forbids adjacent bread if pastry fat leaks under it. | rema_pastry_leak_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_1.xlog`
- `xlog/scenarios/smicha86/u04/yd_97/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_97/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ordinary milk bread and tail-fat-oven bread are forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Plain parve bread is outside this seif's restrictions. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | One-meal amount and distinct shape are permission boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's special-bread and pastry permissions are visible beside fat-leak risk. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_1/explain/*.json`
- Regression evidence: 64 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_97/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s97_seif_1"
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
