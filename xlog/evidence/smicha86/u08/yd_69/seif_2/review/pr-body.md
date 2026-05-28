# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_2`
- Branch: `encode/smicha86/u08/yd-69/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:2` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:2` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_2_salted_unwashed_requires_wash_and_resalt` | `YD 69:2` | Mechaber requires washing and re-salting meat that was salted without prior washing. | post_salt_repair_requirement | no |
| `claim_yd_69_2_some_forbid_salted_unwashed` | `YD 69:2` | A stricter view forbids meat salted without prior washing. | strict_forbidden_view | no |
| `claim_yd_69_2_rema_custom_forbids_even_weak_or_short_salting` | `YD 69:2` | Rema records the custom to forbid salted-unwashed meat even after weak salting or too-short salting. | rema_strict_custom | no |
| `claim_yd_69_2_great_loss_permits_salted_unwashed` | `YD 69:2` | Rema permits the salted-unwashed meat in a great-loss case. | great_loss_exception | no |
| `claim_yd_69_2_slight_prior_rinse_permits_bedieved` | `YD 69:2` | A slight pre-salting rinse permits the meat after the fact. | slight_prior_rinse_bedieved | no |
| `claim_yd_69_2_sixty_against_surface_blood_permits` | `YD 69:2` | A piece with sixty against the surface blood is permitted. | sixty_against_surface_blood_exception | no |
| `claim_yd_69_2_unwashed_piece_salted_with_others_others_permitted` | `YD 69:2` | Other pieces salted together with one unwashed piece remain permitted. | mixed_pieces_other_pieces_permitted | no |
| `claim_yd_69_2_unwashed_piece_salted_with_others_unwashed_piece_forbidden` | `YD 69:2` | The unwashed piece itself is forbidden when salted together with other pieces. | mixed_pieces_unwashed_piece_forbidden | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Post-salt repair, strict forbidden view, Rema custom, great-loss leniency, slight-rinse leniency, sixty-against-blood leniency, and mixed-piece outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Washed-before-salting, non-meat, loss without salted-unwashed state, slight rinse without salting, and all-washed mixed pieces do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Weak salting, short salting, repair attempt, and piece-identity boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures repairability dispute and Rema custom exceptions for great loss and sixty against blood. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exceptions, conflicts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_2/explain/*.json`
- Regression evidence: 121 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The wash-and-resalt repair rule is faithful.
- [ ] The stricter forbidden view and Rema custom are faithfully represented.
- [ ] The weak-salting and short-salting boundaries are faithful.
- [ ] The great-loss, slight-rinse, and sixty-against-blood leniencies are faithful.
- [ ] The mixed-piece isolation rule is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_2"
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
