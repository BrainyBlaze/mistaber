# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s107_seif_2`
- Branch: `encode/smicha86/u07/yd-107/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_107/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 107:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 107` | `xlog/evidence/smicha86/u07/yd_107/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_107_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 107:2` | `xlog/evidence/smicha86/u07/yd_107/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 107:2` | `xlog/evidence/smicha86/u07/yd_107/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_107_2_repugnant_item_removed_food_permitted` | `YD 107:2` | A fly or similar repugnant item found in cooked food is removed, and the food remains permitted because its pagum emission does not forbid the dish. | repugnant_pagum_food_permission | no |
| `claim_yd_107_2_rema_lenient_custom_primary_for_repugnant_item` | `YD 107:2` | The accepted custom follows the lenient view for repugnant items and should not be changed. | accepted_rema_lenient_custom | no |
| `claim_yd_107_2_some_stringent_repugnant_view` | `YD 107:2` | Some authorities are stringent about the repugnant-item case, but the source rejects changing the accepted lenient custom. | rejected_stringent_view | no |
| `claim_yd_107_2_do_not_return_spoon_after_non_pagum_forbidden_item` | `YD 107:2` | If an impure fish or other non-pagum forbidden item was removed from the pot with a spoon, the spoon may not be returned to the pot. | spoon_return_prohibition | no |
| `claim_yd_107_2_returned_spoon_requires_sixty_against_forbidden_item_not_spoon` | `YD 107:2` | If the spoon was returned, the pot needs sixty against the forbidden item, not against the whole spoon. | returned_spoon_sixty_boundary | no |
| `claim_yd_107_2_spoon_food_with_forbidden_item_requires_sixty_against_both` | `YD 107:2` | If the spoon also held some food with the forbidden item and was returned, the pot needs sixty against the forbidden item and that food. | spoon_food_chann_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_107/smicha86_u07_s107_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_107/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_107/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_107/smicha86_u07_s107_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching repugnant-item, accepted custom, spoon-return, and sixty-boundary cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete pagum, spoon, return, and spoon-food condition sets do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates pagum repugnant-item permission from non-pagum spoon-return and spoon-food sixty boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records accepted lenient custom against the rejected stringent repugnant-item view and records spoon-return exceptions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and boundary conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_107/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_107/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_107/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_107/seif_2/explain/*.json`
- Regression evidence: 110 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_107/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_107/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_107/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The repugnant-item pagum permission is faithful.
- [ ] The accepted custom against the stringent view is faithful.
- [ ] The non-pagum forbidden-item spoon-return prohibition is faithful.
- [ ] The returned-spoon sixty calculation against the forbidden item, not the whole spoon, is faithful.
- [ ] The spoon-food chann boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s107_seif_2"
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
