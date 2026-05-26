# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_7`
- Branch: `encode/smicha86/u03/yd-92/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:7` | `xlog/evidence/smicha86/u03/yd_92/seif_7/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_7_pressing_need_sixty_leniency`, `claim_yd_92_7_rema_pressing_need_custom`, `claim_yd_92_7_floor_spill_second_vessel_pot_forbidden_food_permitted`, `claim_yd_92_7_interrupted_stream_to_cold_pot_second_vessel`, `claim_yd_92_7_uninterrupted_stream_forbids_cold_pot_food_permitted_kelipah`, `claim_yd_92_7_hot_receiving_pot_everything_forbidden_lower_prevails`, `claim_yd_92_7_lid_drop_like_opposite_sauce_when_boiling` |
| `Shulchan Arukh, Yoreh De'ah 92:7` | `xlog/evidence/smicha86/u03/yd_92/seif_7/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:7` | `xlog/evidence/smicha86/u03/yd_92/seif_7/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_7_pressing_need_sixty_leniency` | `YD 92:7` | Some permit in pressing circumstances, such as erev Shabbat, with sixty even when the drop is not opposite the sauce and not on the fire side. | leniency | no |
| `claim_yd_92_7_rema_pressing_need_custom` | `YD 92:7` | Rema records that this pressing-need leniency is the custom. | gloss_custom | no |
| `claim_yd_92_7_floor_spill_second_vessel_pot_forbidden_food_permitted` | `YD 92:7` | A hot forbidden floor spill away from the fire is second-vessel treatment; the pot is forbidden but the food is permitted because the lower item prevails. | gloss_boundary | no |
| `claim_yd_92_7_interrupted_stream_to_cold_pot_second_vessel` | `YD 92:7` | An interrupted stream from a boiling pot to a cold pot is treated like a second vessel. | gloss_boundary | no |
| `claim_yd_92_7_uninterrupted_stream_forbids_cold_pot_food_permitted_kelipah` | `YD 92:7` | An uninterrupted yad-soledet stream is like pouring: the cold pot is forbidden, but the food remains permitted because pouring forbids only kelipah. | gloss_boundary | no |
| `claim_yd_92_7_hot_receiving_pot_everything_forbidden_lower_prevails` | `YD 92:7` | A stream reaching a hot first-vessel receiving pot forbids everything, even if the stream is cold, because the lower item prevails. | gloss_boundary | no |
| `claim_yd_92_7_lid_drop_like_opposite_sauce_when_boiling` | `YD 92:7` | A drop on a lid is treated like a drop opposite the sauce when the pot has begun boiling and steam returns from the lid to the sauce. | gloss_rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_7.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_7/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Pressing-need leniency with sixty and Rema custom acceptance. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Floor-spill second-vessel treatment, pot forbidden, food permitted, and no all-forbidden hot-first-vessel outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Interrupted stream, uninterrupted irui, hot first-vessel receiving pot, and boiling-lid boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_7/explain/*.json`
- Regression evidence: 39 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_7"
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
