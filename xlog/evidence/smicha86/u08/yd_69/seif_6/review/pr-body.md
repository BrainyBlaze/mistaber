# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_6`
- Branch: `encode/smicha86/u08/yd-69/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:6` | `xlog/evidence/smicha86/u08/yd_69/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:6` | `xlog/evidence/smicha86/u08/yd_69/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_6_minimum_mil_duration` | `YD 69:6` | Mechaber requires salting time not to be less than the time to walk a mil, about one third of an hour. | salting_duration_minimum | no |
| `claim_yd_69_6_rema_mil_reliable_bedieved_or_need` | `YD 69:6` | Rema allows relying on a mil-duration salting time after the fact, or initially for guests or Shabbat. | mil_duration_exception | no |
| `claim_yd_69_6_rema_custom_one_hour_no_change` | `YD 69:6` | Rema records the ordinary custom to salt for one hour, which should not be changed absent the exception conditions. | ordinary_one_hour_custom | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_6.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_6/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Meat in salting context receives the mil-duration floor, Rema's mil reliance exceptions, and the ordinary one-hour custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing meat or salting-meat context do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates less-than-mil non-reliance, ordinary one-hour custom, and guests/Shabbat exception reliance. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the exception/custom boundary between relying on mil duration and ordinary one-hour salting. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support, authority context, conditions, exception, and conflict boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_6/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_6/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_6/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_6/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_6/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The mil-duration minimum is faithful.
- [ ] The about-one-third-hour equivalence is faithful.
- [ ] The after-the-fact mil-duration reliance is faithful.
- [ ] The guests-or-Shabbat initial reliance exception is faithful.
- [ ] The ordinary one-hour custom is faithful.
- [ ] The exception/custom boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_6"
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
