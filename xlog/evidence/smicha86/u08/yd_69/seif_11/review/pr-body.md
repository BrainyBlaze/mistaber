# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_11`
- Branch: `encode/smicha86/u08/yd-69/seif-11`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_11/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:11`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_11_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:11` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:11` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_11_unsalted_cooked_requires_sixty` | `YD 69:11` | Mechaber requires sixty against meat that was cooked without being salted. | unsalted_cooked_sixty_requirement | no |
| `claim_yd_69_11_sixty_permits_everything` | `YD 69:11` | Mechaber permits everything in the pot when the pot has sixty against the meat cooked without salting. | unsalted_cooked_sixty_permission | no |
| `claim_yd_69_11_rema_piece_forbidden_custom` | `YD 69:11` | Rema says the custom is to forbid the unsalted cooked piece itself even when there is sixty against it. | rema_piece_forbidden_custom | no |
| `claim_yd_69_11_rema_pressing_need_leniency` | `YD 69:11` | Rema allows relying on the lenient view in a pressing need, including Shabbat honor or guests. | rema_need_leniency | no |
| `claim_yd_69_11_improper_salting_as_unsalted` | `YD 69:11` | Rema treats improperly salted meat as unsalted. | improper_salting_unsalted_status | no |
| `claim_yd_69_11_three_days_unsalted_as_unsalted_and_sixty` | `YD 69:11` | Rema treats meat left three days without salting as unsalted even after later salting, and requires sixty against it if it was cooked. | three_days_unsalted_sixty_requirement | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_11.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_11/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_11/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_11.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Unsalted cooked meat cases produce sixty requirement, Mechaber permission with sixty, Rema custom prohibition, pressing-need leniency, improper-salting status, and three-day unsalted outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing unsalted cooking, meat status, or defective salting categories do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates sixty requirement without permission, ordinary custom prohibition with sixty, and pressing-need leniency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Mechaber/Rema permission-versus-piece-prohibition boundary and pressing-need exception to Rema custom. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, authority contexts, conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_11/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_11/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_11/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_11/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_11/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_11/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_11/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The Mechaber sixty requirement for meat cooked without salting is faithful.
- [ ] The Mechaber permission when sixty exists is faithful.
- [ ] The Rema custom forbidding the piece itself even with sixty is faithful.
- [ ] The pressing-need leniency for Shabbat honor or guests is faithful.
- [ ] The improper-salting-as-unsalted boundary is faithful.
- [ ] The three-days-unsalted status and cooked-sixty requirement are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_11"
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
