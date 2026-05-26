# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_4`
- Branch: `encode/smicha86/u03/yd-92/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:4` | `xlog/evidence/smicha86/u03/yd_92/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_4_mechaber_chann_only_meat_milk`, `claim_yd_92_4_other_issur_sixty_original_and_piece_permitted`, `claim_yd_92_4_rema_custom_chann_all_prohibitions`, `claim_yd_92_4_rema_chann_attached_or_outside_sauce`, `claim_yd_92_4_rema_partial_in_sauce_no_chann_piece_stringent`, `claim_yd_92_4_rema_meat_milk_chann_even_partial_sauce`, `claim_yd_92_4_liquid_mixture_loss_leniency_other_issur_not_meat_milk`, `claim_yd_92_4_dry_dry_no_chann_any_issur`, `claim_yd_92_4_vessel_absorption_no_chann` |
| `Shulchan Arukh, Yoreh De'ah 92:4` | `xlog/evidence/smicha86/u03/yd_92/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:4` | `xlog/evidence/smicha86/u03/yd_92/seif_4/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_4_mechaber_chann_only_meat_milk` | `YD 92:4` | Mechaber limits CHANN to meat-milk and excludes other prohibitions. | rule | no |
| `claim_yd_92_4_other_issur_sixty_original_and_piece_permitted` | `YD 92:4` | Other-prohibition absorption later needs only sixty against the original issur, and the piece returns permitted. | boundary | no |
| `claim_yd_92_4_rema_custom_chann_all_prohibitions` | `YD 92:4` | Rema records the custom to apply CHANN to all prohibitions. | authority_custom | no |
| `claim_yd_92_4_rema_chann_attached_or_outside_sauce` | `YD 92:4` | Rema's broad custom applies when issur is attached or the whole piece is outside sauce. | boundary | no |
| `claim_yd_92_4_rema_partial_in_sauce_no_chann_piece_stringent` | `YD 92:4` | For other issur, partial-in-sauce without attachment lets the pot join, with stringency on the piece. | boundary | no |
| `claim_yd_92_4_rema_meat_milk_chann_even_partial_sauce` | `YD 92:4` | Meat-milk keeps CHANN even in the partial-in-sauce, unattached case. | exception | no |
| `claim_yd_92_4_liquid_mixture_loss_leniency_other_issur_not_meat_milk` | `YD 92:4` | Liquid-mixture great-loss leniency applies for other issur, not meat-milk. | loss_leniency | no |
| `claim_yd_92_4_dry_dry_no_chann_any_issur` | `YD 92:4` | Dry-in-dry mixtures do not get CHANN for any issur. | boundary | no |
| `claim_yd_92_4_vessel_absorption_no_chann` | `YD 92:4` | Absorbed issur in a vessel does not make the vessel CHANN; measure only absorbed issur. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_4.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_4/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Mechaber other-prohibition original-issur measurement and return of the absorbing piece. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Meat-milk rejects the other-prohibition partial-sauce leniency. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema attached, outside-sauce, partial-sauce, liquid-loss, dry-dry, and vessel boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber and Rema CHANN-scope disagreement. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_4/explain/*.json`
- Regression evidence: 36 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_4"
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
