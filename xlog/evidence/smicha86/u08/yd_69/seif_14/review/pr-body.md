# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_14`
- Branch: `encode/smicha86/u08/yd-69/seif-14`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_14/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:14`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_14_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:14` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:14` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_14_three_day_piece_nullified_in_majority` | `YD 69:14` | Mechaber rules that a three-day-unsalted piece mixed with other pieces is nullified by a majority. | three_day_unsalted_piece_majority_nullification | no |
| `claim_yd_69_14_all_pieces_may_be_cooked` | `YD 69:14` | Mechaber permits cooking all pieces when the three-day-unsalted piece is nullified in the majority. | post_nullification_cooking_permission | no |
| `claim_yd_69_14_even_honorable_piece_nullified` | `YD 69:14` | Mechaber applies the majority-nullification ruling even to a piece fit to be served honorably. | honorable_piece_not_excluded | no |
| `claim_yd_69_14_rema_cooked_unsalted_then_mixed_same_rule` | `YD 69:14` | Rema applies the same majority-nullification and cooking permission to meat cooked without salting and then mixed with other pieces. | cooked_unsalted_afterward_mixture_same_rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_14.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_14/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_14/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `contains`, `conflict`, `exception_to` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_14.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Three-day-unsalted meat mixed into a permissible majority is nullified and all pieces may be cooked, including a fit-to-be-honored piece, and Rema's cooked-without-salting-afterward mixture receives the same rule. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | No mixture, no permissible majority, no three-day status, no after-cooking mixture, or non-meat cases do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates majority-present from majority-absent cases, keeps the honorable-piece inclusion, and validates the Rema cooked-unsalted-afterward mixture boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies this slice introduces no local exception or conflict facts; the source records a local inclusion rule rather than a dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, authority contexts, and conditions are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_14/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_14/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_14/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_14/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_14/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_14/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_14/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The three-day-unsalted meat majority-nullification ruling is faithful.
- [ ] The all-pieces cooking permission after majority nullification is faithful.
- [ ] The fit-to-be-served-honorably inclusion is faithful.
- [ ] The Rema cooked-without-salting-afterward mixture same-rule clause is faithful.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_14"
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
