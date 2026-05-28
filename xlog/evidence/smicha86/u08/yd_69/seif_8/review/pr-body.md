# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_8`
- Branch: `encode/smicha86/u08/yd-69/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:8`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_8/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_8_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:8` | `xlog/evidence/smicha86/u08/yd_69/seif_8/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:8` | `xlog/evidence/smicha86/u08/yd_69/seif_8/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_8_unprecleaned_meat_not_forbidden_with_vessel_water` | `YD 69:8` | Mechaber does not forbid post-salting meat placed in the rinsing vessel without prior salt removal when the vessel water weakens the salt. | unprecleaned_meat_vessel_water_permission | no |
| `claim_yd_69_8_rema_small_water_nullifies_tzir` | `YD 69:8` | Rema treats even a small amount of vessel water as enough to weaken the brine's salt potency. | small_water_brine_weakening | no |
| `claim_yd_69_8_rema_empty_vessel_short_time_permitted` | `YD 69:8` | Rema permits relying on the view that brief empty-vessel placement during the first rinsing does not forbid the meat. | empty_vessel_short_interval_leniency | no |
| `claim_yd_69_8_rema_after_first_rinse_no_concern` | `YD 69:8` | Rema limits the empty-vessel concern to the first rinse and removes the concern after the first rinse. | after_first_rinse_boundary | no |
| `claim_yd_69_8_rema_no_difference_vessel_status` | `YD 69:8` | Rema treats kosher, treif, and dairy vessels alike for this rinsing rule when the salt potency is nullified. | vessel_status_equivalence | no |
| `claim_yd_69_8_rema_dirty_dairy_or_treif_vessel_permitted_with_water` | `YD 69:8` | Rema permits meat rinsed in a dirty dairy or treif vessel when a little water weakens the salt so the cold vessel is not treated like hot cooking. | dirty_vessel_water_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_8.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_8/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_8/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_8.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Post-salting rinsing cases produce vessel-water, small-water, empty-vessel short-time, after-first-rinse, and dirty dairy/treif vessel permissions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing meat, post-salting rinsing context, water weakening, or short-interval facts do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates first-rinse empty-vessel short interval, after-first-rinse no-concern, and dirty-vessel water boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the exception and review boundary between water-in-vessel safeguard and empty-vessel leniencies. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support, authority context, conditions, exceptions, and conflict boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_8/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_8/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_8/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_8/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_8/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_8/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The vessel-water permission for meat not shaken/rinsed before placement is faithful.
- [ ] The small-water weakening of `tzir`/brine is faithful.
- [ ] The empty-vessel short-time leniency is faithful.
- [ ] The after-first-rinse no-concern boundary is faithful.
- [ ] The kosher/treif/dairy vessel equivalence is faithful.
- [ ] The dirty dairy/treif vessel permission with water weakening is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_8"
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
