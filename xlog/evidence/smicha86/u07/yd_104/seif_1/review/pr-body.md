# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s104_seif_1`
- Branch: `encode/smicha86/u07/yd-104/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_104/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 104:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 104` | `xlog/evidence/smicha86/u07/yd_104/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_104_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 104:1` | `xlog/evidence/smicha86/u07/yd_104/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 104:1` | `xlog/evidence/smicha86/u07/yd_104/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_104_1_field_mouse_improves_taste` | `YD 104:1` | A field mouse is treated as imparting improving taste. | taste_status | no |
| `claim_yd_104_1_house_mouse_doubt_beer_vinegar_taste` | `YD 104:1` | A house mouse has unresolved improving-or-spoiling taste status in beer or vinegar. | taste_status | no |
| `claim_yd_104_1_cold_whole_removed_before_day_permitted` | `YD 104:1` | Cold beer or vinegar is permitted when the house mouse is removed whole before twenty-four hours. | permission_rule | no |
| `claim_yd_104_1_hot_or_day_with_no_remnant_requires_sixty` | `YD 104:1` | Hot contact or twenty-four-hour cold contact requires sixty against the mouse and no remaining mouse substance for permission. | sixty_permission_rule | no |
| `claim_yd_104_1_unfilterable_fragments_forbid_all` | `YD 104:1` | Unfilterable small forbidden-creature pieces in thick food forbid the whole mixture. | prohibition_rule | no |
| `claim_yd_104_1_rema_sheretz_only_unfilterable_concern` | `YD 104:1` | Rema limits the unremovable-substance concern to sheretz, not other forbidden items. | rema_scope_rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_104/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_104/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Field/house mouse taste status, cold under-day removal, and hot/day-with-sixty permission fire for source-matching cases. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing whole removal, under-day timing, sixty, or sheretz scope produce only taste-status outcomes, not permission/prohibition outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates under-day cold permission from twenty-four-hour sixty permission and filterable from unfilterable fragments. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the Mechaber unfilterable-sheretz prohibition and Rema scope limit for other issurim. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, and the Rema scope-limit conflict fact are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_104/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_104/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_104/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_104/seif_1/explain/*.json`
- Regression evidence: 104 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_104/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_104/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_104/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, scope-limit, and substance-removal handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s104_seif_1"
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
