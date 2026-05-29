# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s104_seif_1`
- Branch: `encode/smicha86/u06/yd-104/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_104/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 104:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 104` | `xlog/evidence/smicha86/u06/yd_104/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_104_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 104:1` | `xlog/evidence/smicha86/u06/yd_104/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 104:1` | `xlog/evidence/smicha86/u06/yd_104/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_104_1_field_mouse_improves_taste` | `YD 104:1` | A field mouse is treated as giving an improving taste in a mixture. | taste_status_rule | no |
| `claim_yd_104_1_house_mouse_uncertain_beer_vinegar` | `YD 104:1` | A house mouse in beer or vinegar has uncertain taste status. | uncertainty_status | no |
| `claim_yd_104_1_cold_short_whole_removed_permitted` | `YD 104:1` | Cold beer or vinegar remains permitted when the mouse is removed whole before twenty-four hours. | permission_rule | no |
| `claim_yd_104_1_hot_or_soaked_filterable_sixty_permits` | `YD 104:1` | Hot beer or vinegar, or cold beer or vinegar after twenty-four hours, is permitted when no mouse substance remains and there is sixty against the mouse. | permission_boundary | no |
| `claim_yd_104_1_unfilterable_thick_food_forbidden` | `YD 104:1` | Unfilterable small pieces of the mouse in thick food forbid the entire mixture because actual prohibited substance may be eaten unnoticed. | prohibition_rule | no |
| `claim_yd_104_1_rema_other_issur_no_sheretz_concern` | `YD 104:1` | Rema limits the unextractable-substance concern to sheretz; other prohibited items do not receive that special concern. | rema_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u06_s104_seif_1.xlog`
- `xlog/scenarios/smicha86/u06/yd_104/seif_1/*.xlog`
- `xlog/evidence/smicha86/u06/yd_104/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u06_s104_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | All source-matching cases fire across taste status, permission, prohibition, and Rema limitation. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing whole removal, sixty, thick-food unfilterability, or unextractable remnant produce no YD 104:1 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates cold short-duration permission from twenty-four-hour and hot cases requiring sixty, and from unfilterable thick-food prohibition. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the source's uncertainty and Rema limitation without adding an internal conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, and rule support are queryable, and no conflict fact is introduced. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_104/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_104/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_104/seif_1/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_104/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Uncertainty, Rema limitation, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s104_seif_1"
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
