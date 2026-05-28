# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_15`
- Branch: `encode/smicha86/u08/yd-69/seif-15`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_15/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:15`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_15_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:15` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:15` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_15_blood_stained_soaked_day_roast_only` | `YD 69:15` | Mechaber reports the view that blood-stained meat soaked in water for twenty-four hours may be eaten only roasted when there is no sixty in the water against it. | blood_stained_day_soak_roast_only | no |
| `claim_yd_69_15_sixty_in_water_allows_beyond_roasting` | `YD 69:15` | Mechaber's reported restriction has a sixty-in-water exception. | sixty_water_exception | no |
| `claim_yd_69_15_rema_custom_forbids_even_roast` | `YD 69:15` | Rema records the accepted custom to forbid blood-stained meat soaked in water for twenty-four hours even for roasting when the sixty exception is absent. | rema_custom_even_roasting_forbidden | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_15.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_15/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_15/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_15.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Blood-stained meat soaked in water for twenty-four hours without sixty receives Mechaber's roast-only outcome and Rema's stricter custom outcome; the sixty-in-water case receives the exception outcome. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing blood staining, missing twenty-four-hour soaking, missing meat status, or unrelated cases do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the no-sixty roast-only/custom-forbidden case from the has-sixty exception case. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the Rema/custom clause is represented as a stricter local exception and conflict boundary against the reported roast-only view. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, authority contexts, conditions, exception, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_15/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_15/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_15/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_15/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_15/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_15/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_15/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The twenty-four-hour blood-stained soak roast-only restriction is faithful.
- [ ] The sixty-in-water exception is faithful.
- [ ] The Rema/custom clause forbidding even roasting is faithful.
- [ ] The exception and conflict boundary representation is acceptable.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_15"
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
