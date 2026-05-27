# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s103_seif_2`
- Branch: `encode/smicha86/u06/yd-103/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_103/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 103:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 103` | `xlog/evidence/smicha86/u06/yd_103/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_103_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 103:2` | `xlog/evidence/smicha86/u06/yd_103/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 103:2` | `xlog/evidence/smicha86/u06/yd_103/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_103_2_slight_pagum_suffices` | `YD 103:2` | Slight detrimental taste from beginning to end suffices; the food need not be unfit to eat. | noten_taam_lifgam_permission | no |
| `claim_yd_103_2_small_issur_majority_heter_scope` | `YD 103:2` | One opinion scopes the slight-spoilage permission to small forbidden substance in much permitted food. | limiting_opinion_scope | no |
| `claim_yd_103_2_large_or_equal_substance_requires_unfit` | `YD 103:2` | The limiting opinion requires full unfitness for large or equal forbidden substance. | ratio_exception | no |
| `claim_yd_103_2_taste_only_slight_pagum_permits` | `YD 103:2` | Taste-only forbidden presence remains permitted by slight detriment even when the forbidden taste share is large. | taste_only_exception | no |
| `claim_yd_103_2_quantity_benefit_stringency` | `YD 103:2` | A stringent opinion forbids when the added forbidden quantity improves the usable measure more than the taste loss harms it. | quantity_benefit_stringency | no |
| `claim_yd_103_2_non_continuous_pagum_forbidden` | `YD 103:2` | The permission requires continuous detriment; improving then worsening, or worsening then improving, is forbidden. | temporal_boundary | no |
| `claim_yd_103_2_rema_food_permitted_but_pot_forbidden` | `YD 103:2` | Rema records that the food can be permitted while the pot remains forbidden. | vessel_status | no |
| `claim_yd_103_2_rema_second_food_within_day_needs_sixty` | `YD 103:2` | Reusing that pot within twenty-four hours for a second food improved by the first forbidden taste requires sixty. | second_cooking_threshold | no |
| `claim_yd_103_2_rema_spoon_second_pagum_pot_permitted` | `YD 103:2` | Spoon transfer into a second dish that is also worsened does not forbid the pot. | vessel_boundary | no |
| `claim_yd_103_2_rema_tasteless_honey_cauldron_permitted` | `YD 103:2` | Tasteless bee legs in a honey cauldron do not forbid the cauldron. | tasteless_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_2.xlog`
- `xlog/scenarios/smicha86/u06/yd_103/seif_2/*.xlog`
- `xlog/evidence/smicha86/u06/yd_103/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Slight continuous spoilage, the limiting opinion's small-issur scope, the taste-only exception, and Rema's vessel boundaries produce expected outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Improving taste, second cooking outside twenty-four hours, and spoon transfer that improves the second food produce no YD 103:2 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates large/equal forbidden substance, full spoilage, quantity-benefit stringency, and non-continuous taste change. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber's slight-spoilage baseline is shown alongside the limiting and stringent opinions that require full spoilage in specified cases. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, rule support, exception links, and conflict links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_103/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u06/yd_103/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_103/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_103/seif_2/explain/*.json`
- Regression evidence: 98 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_103/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u06/yd_103/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_103/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s103_seif_2"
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
