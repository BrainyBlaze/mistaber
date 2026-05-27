# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s103_seif_5`
- Branch: `encode/smicha86/u06/yd-103/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_103/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 103:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 103` | `xlog/evidence/smicha86/u06/yd_103/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_103_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 103:5` | `xlog/evidence/smicha86/u06/yd_103/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 103:5` | `xlog/evidence/smicha86/u06/yd_103/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_103_5_non_bat_yoma_rinsed_permits` | `YD 103:5` | Food cooked in a forbidden-food pot is permitted when the pot is not bat yoma and has been rinsed with no residue. | baseline_permission | no |
| `claim_yd_103_5_bat_yoma_time_boundary` | `YD 103:5` | The pot is bat yoma within twenty-four hours of forbidden cooking and not bat yoma after that period. | definition_boundary | no |
| `claim_yd_103_5_unrinsed_residue_forbids` | `YD 103:5` | Unrinsed residue in the pot forbids the cooked food when there is no sixty-to-one neutralization against the residue. | baseline_limitation | no |
| `claim_yd_103_5_lenient_unrinsed_opinion_permits` | `YD 103:5` | A recorded lenient opinion permits even when cooking occurred before rinsing. | dissenting_opinion | no |
| `claim_yd_103_5_rema_sixty_against_residue_permits` | `YD 103:5` | Rema permits when there is sixty against the stuck residue in a non-bat-yoma pot and records this as accepted practice. | rema_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_5.xlog`
- `xlog/scenarios/smicha86/u06/yd_103/seif_5/*.xlog`
- `xlog/evidence/smicha86/u06/yd_103/seif_5/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Clean non-bat-yoma, after-twenty-four-hours, and Rema sixty-against-residue cases produce expected outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing required source conditions produce no YD 103:5 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the twenty-four-hour status boundary and no-sixty versus sixty-against-residue cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber's unrinsed-residue prohibition is shown alongside the lenient opinion's permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, rule support, exception links, and conflict link are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_103/seif_5/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u06/yd_103/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_103/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_103/seif_5/explain/*.json`
- Regression evidence: 101 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_103/seif_5/regression/`
- Regression summary: `xlog/evidence/smicha86/u06/yd_103/seif_5/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_103/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, conflict, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s103_seif_5"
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
