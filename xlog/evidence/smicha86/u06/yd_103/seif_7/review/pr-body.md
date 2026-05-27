# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s103_seif_7`
- Branch: `encode/smicha86/u06/yd-103/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_103/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 103:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 103` | `xlog/evidence/smicha86/u06/yd_103/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_103_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 103:7` | `xlog/evidence/smicha86/u06/yd_103/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 103:7` | `xlog/evidence/smicha86/u06/yd_103/seif_7/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_103_7_water_before_night_extends_bat_yoma` | `YD 103:7` | If water is heated before one night has passed in a pot that absorbed meat and milk, the pot is bat yoma until twenty-four hours from water heating. | baseline_status_rule | no |
| `claim_yd_103_7_rema_after_night_permits` | `YD 103:7` | Rema permits when a night has passed after the forbidden meat-and-milk cooking. | rema_permission | no |
| `claim_yd_103_7_rema_night_between_meat_milk_permits_after_water` | `YD 103:7` | Rema permits when a night passed between meat and milk cookings, even if water was heated immediately afterwards. | rema_permission | no |
| `claim_yd_103_7_rema_great_loss_other_issurim_after_twenty_four_hours` | `YD 103:7` | In a place of loss, Rema permits other forbidden absorptions when twenty-four hours have passed from the forbidden cooking. | rema_loss_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_7.xlog`
- `xlog/scenarios/smicha86/u06/yd_103/seif_7/*.xlog`
- `xlog/evidence/smicha86/u06/yd_103/seif_7/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | The before-night water-heating extension and the three Rema permission boundaries fire for source-matching cases. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing water heating, night elapsed, or place-of-loss conditions produce no YD 103:7 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates before-night water heating from after-night permission and great-loss other-issurim cases from ordinary-loss cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the Mechaber baseline and Rema boundary outcomes without adding an internal conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, and rule support are queryable, and no conflict fact is introduced. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_103/seif_7/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u06/yd_103/seif_7/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_103/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_103/seif_7/explain/*.json`
- Regression evidence: 103 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_103/seif_7/regression/`
- Regression summary: `xlog/evidence/smicha86/u06/yd_103/seif_7/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_103/seif_7/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s103_seif_7"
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
