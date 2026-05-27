# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s99_seif_4`
- Branch: `encode/smicha86/u05/yd-99/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_99/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 99:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 99` | `xlog/evidence/smicha86/u05/yd_99/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_99_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 99:4` | `xlog/evidence/smicha86/u05/yd_99/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 99:4` | `xlog/evidence/smicha86/u05/yd_99/seif_4/sources/seif-translations.json` | English translation query fetched through Sefaria MCP; no translation payload was returned | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_99_4_measure_sauce_sediment_pieces` | `YD 99:4` | Nullification measurement includes sauce or gravy, pot sediment, and pieces. | measure_present_components | no |
| `claim_yd_99_4_present_state_measurement_after_reduction` | `YD 99:4` | For a different-kind mixture, measurement follows the present state before us even if heter was initially larger and diminished during cooking. | present_state_measurement_for_different_kind_mixture | no |
| `claim_yd_99_4_same_kind_pot_wall_absorption_counts` | `YD 99:4` | For a same-kind mixture, absorbed matter remaining in the pot walls counts by careful estimate as if present. | same_kind_pot_wall_absorption_counts_by_estimate | no |
| `claim_yd_99_4_fire_loss_excluded_from_measurement` | `YD 99:4` | Matter lost by fire is excluded because it is entirely gone. | fire_loss_excluded_from_measurement | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_4.xlog`
- `xlog/scenarios/smicha86/u05/yd_99/seif_4/*.xlog`
- `xlog/evidence/smicha86/u05/yd_99/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Present sauce, sediment, pieces, and same-kind pot-wall absorption cases produce the expected measurement outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing measurement context, different-kind pot-wall absorption, or missing careful estimate prevents this seif's outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Different-kind present-state reduction and entirely-gone fire loss produce their distinct measurement outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The encoded YD 99:4 rules contain no authority conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_99/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_99/seif_4/explain/*.json`
- Regression evidence: 79 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_99/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_99/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s99_seif_4"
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
