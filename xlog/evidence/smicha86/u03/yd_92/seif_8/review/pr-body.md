# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_8`
- Branch: `encode/smicha86/u03/yd-92/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:8`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:8` | `xlog/evidence/smicha86/u03/yd_92/seif_8/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_8_dairy_steam_forbids_meat_pot`, `claim_yd_92_8_rema_requires_sixty_against_milk_in_pan`, `claim_yd_92_8_uncovered_direct_yad_soledet_steam_conditions`, `claim_yd_92_8_cool_steam_and_drying_meat_permitted`, `claim_yd_92_8_covered_pan_permitted_like_touching_pots`, `claim_yd_92_8_lechatchila_avoid_steam_arrangement` |
| `Shulchan Arukh, Yoreh De'ah 92:8` | `xlog/evidence/smicha86/u03/yd_92/seif_8/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:8` | `xlog/evidence/smicha86/u03/yd_92/seif_8/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_8_dairy_steam_forbids_meat_pot` | `YD 92:8` | A dairy pan below a meat pot forbids the meat pot because steam rises and is absorbed in it. | steam_transfer_rule | no |
| `claim_yd_92_8_rema_requires_sixty_against_milk_in_pan` | `YD 92:8` | Rema requires sixty in the upper pot against milk in the lower pan. | gloss_measure | no |
| `claim_yd_92_8_uncovered_direct_yad_soledet_steam_conditions` | `YD 92:8` | The steam rule applies only for uncovered, direct food steam that is yad soledet at the upper pot. | gloss_condition | no |
| `claim_yd_92_8_cool_steam_and_drying_meat_permitted` | `YD 92:8` | If steam is not yad soledet, everything is permitted, including hanging meat to dry above dairy pots. | gloss_exception | no |
| `claim_yd_92_8_covered_pan_permitted_like_touching_pots` | `YD 92:8` | A covered lower pan permits everything, like two touching pots that do not forbid one another. | gloss_exception | no |
| `claim_yd_92_8_lechatchila_avoid_steam_arrangement` | `YD 92:8` | Initially one should avoid these arrangements. | gloss_caution | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_8.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_8/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_8/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_8.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Uncovered direct yad-soledet dairy steam forbids and requires sixty. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cool steam and meat-drying custom are permitted and reject the forbidden outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Covered-pan permission and lechatchila avoidance. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_8/explain/*.json`
- Regression evidence: 40 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_8/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_8/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_8"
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
