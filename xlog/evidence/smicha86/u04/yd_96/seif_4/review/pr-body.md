# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_4`
- Branch: `encode/smicha86/u04/yd-96/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 96` | `xlog/evidence/smicha86/u04/yd_96/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_96_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 96:4` | `xlog/evidence/smicha86/u04/yd_96/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 96:4` | `xlog/evidence/smicha86/u04/yd_96/seif_4/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_96_4_lemon_juice_brought_by_gentiles_permitted` | `YD 96:4` | Lemon juice brought by gentiles is permitted. | gentile_lemon_juice_permission | no |
| `claim_yd_96_4_salted_fish_pieces_in_barrels_brought_by_gentiles_permitted` | `YD 96:4` | Cut salted-fish pieces brought by gentiles in barrels are permitted. | gentile_salted_fish_barrel_permission | no |
| `claim_yd_96_4_rema_large_batch_knife_taste_nullification_permits_all` | `YD 96:4` | Rema permits a large batch where initial knife-tainted pieces are nullified and later pieces do not absorb remaining knife taste. | large_batch_knife_taste_nullification_permission | no |
| `claim_yd_96_4_rema_lenient_places_eat_cut_cabbage_kompast` | `YD 96:4` | Rema records places with a lenient custom to eat cut cabbage called kompast. | lenient_cut_cabbage_custom | no |
| `claim_yd_96_4_rema_strict_places_for_cabbage_must_keep_custom` | `YD 96:4` | Rema records strict places for cut cabbage, and the local strict practice should not be changed. | strict_cut_cabbage_custom_preservation | no |
| `claim_yd_96_4_rema_non_sharp_apples_dried_turnips_permitted_like_lemons` | `YD 96:4` | Rema permits non-sharp foods such as apples or dried turnips like lemons. | non_sharp_food_like_lemons_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_4.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_4/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Gentile lemon juice, salted-fish barrels, and large-batch knife-taste nullification are permitted. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A sharp cut food without batch nullification or local custom is not permitted by this seif. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-sharp apples are permitted like lemons. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Cut cabbage follows local lenient or strict custom. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_4/explain/*.json`
- Regression evidence: 62 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_96/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s96_seif_4"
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
