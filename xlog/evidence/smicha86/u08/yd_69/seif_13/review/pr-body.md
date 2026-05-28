# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_13`
- Branch: `encode/smicha86/u08/yd-69/seif-13`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_13/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:13`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_13_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:13` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:13` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_13_soaking_within_three_extends_window` | `YD 69:13` | Mechaber allows meat soaked in water within the initial three days to be kept for another limited window before salting. | soak_within_three_day_extension | no |
| `claim_yd_69_13_extension_less_half_hour_limit` | `YD 69:13` | Mechaber limits the post-soaking extension to less than a full additional three days. | soak_extension_time_limit | no |
| `claim_yd_69_13_doubt_salted_within_three_permitted` | `YD 69:13` | Rema permits salted meat when it is uncertain whether the salting occurred within the three-day window. | doubt_salted_within_three_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_13.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_13/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_13/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `conflict`, `exception_to` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_13.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Soaking meat within the initial three days permits a limited post-soaking keeping window, and doubtful salting within the three-day window permits the salted meat. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Soaking after three days, full additional three-day delay, doubt without salting, and non-meat soaking do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates less-than-three-days-minus-half-hour extension from a full additional three-day delay, and doubtful timing from certain late salting. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies this slice introduces no local exception or conflict facts; the source encodes an extension and a doubt permission rather than a dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, authority contexts, and conditions are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_13/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_13/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_13/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_13/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_13/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_13/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_13/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The soaking-within-three-days extension is faithful.
- [ ] The less-than-three-days-minus-half-hour limit is faithful.
- [ ] The doubtful salted-within-three-days permission is faithful.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_13"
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
