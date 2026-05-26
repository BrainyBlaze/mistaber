# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_5`
- Branch: `encode/smicha86/u05/yd-98/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:5` | `xlog/evidence/smicha86/u05/yd_98/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:5` | `xlog/evidence/smicha86/u05/yd_98/seif_5/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_5_known_absorption_requires_sixty_against_known_amount` | `YD 98:5` | Known spoon absorption requires sixty only against the known absorbed issur amount. | known_absorbed_amount_measurement | no |
| `claim_yd_98_5_utensil_absorption_no_chann_even_absorbed_issur` | `YD 98:5` | Utensil absorption is not treated as chaticha na'aseit neveilah. | utensil_no_chann_boundary | no |
| `claim_yd_98_5_old_ben_yomo_spoon_requires_sixty_against_whole_spoon` | `YD 98:5` | Old ben-yomo spoon requires sixty against the whole spoon under the first opinion. | old_ben_yomo_whole_spoon_measurement | no |
| `claim_yd_98_5_old_ben_yomo_absorbed_amount_dissent` | `YD 98:5` | Dissenting view measures even an old ben-yomo spoon only against the known absorbed amount. | old_ben_yomo_absorbed_amount_dissent | no |
| `claim_yd_98_5_rema_first_opinion_primary` | `YD 98:5` | Rema treats the first old-ben-yomo spoon opinion as primary. | rema_practical_ruling | no |
| `claim_yd_98_5_earthenware_only_material_distinction` | `YD 98:5` | Some distinguish earthenware from purgeable utensils for utensil-neveilah treatment. | material_distinction_opinion | no |
| `claim_yd_98_5_rema_good_to_be_stringent_material_distinction` | `YD 98:5` | Rema recommends stringency for the earthenware material-distinction view. | rema_stringency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_5.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_5/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Core spoon-absorption measurement rules for known absorption, utensil no-CHANN, and old ben-yomo spoon measurement. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete spoon and earthenware categories do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | New/non-ben-yomo known absorption is contrasted with old ben-yomo and non-earthenware boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Old ben-yomo first opinion versus dissent; utensil no-CHANN versus earthenware stringency. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_5/explain/*.json`
- Regression evidence: 71 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_5"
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
