# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_12`
- Branch: `encode/smicha86/u08/yd-69/seif-12`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_12/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:12`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_12/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_12_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:12` | `xlog/evidence/smicha86/u08/yd_69/seif_12/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:12` | `xlog/evidence/smicha86/u08/yd_69/seif_12/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_12_three_days_blood_dried` | `YD 69:12` | Mechaber treats meat left three full days unsalted as having dried blood inside. | three_day_unsalted_blood_status | no |
| `claim_yd_69_12_salting_no_longer_extracts` | `YD 69:12` | Mechaber rules that salting no longer extracts the blood of meat left three full days unsalted. | salting_no_longer_effective | no |
| `claim_yd_69_12_not_cooked_only_roasted` | `YD 69:12` | Mechaber forbids eating such meat cooked in a pot and permits it only by roasting. | three_day_meat_roasting_only | no |
| `claim_yd_69_12_after_roasting_do_not_cook` | `YD 69:12` | Mechaber forbids cooking the meat after it has been roasted. | after_roasting_cooking_prohibition | no |
| `claim_yd_69_12_if_cooked_after_roasting_permitted` | `YD 69:12` | Mechaber permits the meat after the fact if it was cooked after roasting. | post_fact_cooked_after_roasting_permission | no |
| `claim_yd_69_12_rema_do_not_leave_three_days` | `YD 69:12` | Rema instructs not to leave meat unsalted for three days because of concern it may be cooked. | preventive_three_day_delay_rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_12.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_12/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_12/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_12.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Three-day unsalted meat produces dried-blood status, salting ineffectiveness, cooked-pot prohibition, roasting-only permission, after-roasting cooking boundary, post-fact permission, and Rema preventive delay outcome. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases below three days, salted within time, non-meat, ordinary after-roasting cooking, or missing cooking-risk conditions do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates exact three-day status, under-three-day exclusion, initial after-roasting cooking prohibition, and post-fact cooked-after-roasting permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the initial prohibition versus post-fact permission boundary for cooking after roasting. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, authority contexts, conditions, exception, and conflict are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_12/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_12/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_12/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_12/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_12/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_12/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_12/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The three-full-days-unsalted blood-drying status is faithful.
- [ ] The salting-no-longer-extracts boundary is faithful.
- [ ] The cooked-pot prohibition and roasting-only permission are faithful.
- [ ] The after-roasting cooking prohibition is faithful.
- [ ] The post-fact permission if cooked after roasting is faithful.
- [ ] The Rema preventive rule not to leave meat unsalted three days is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_12"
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
