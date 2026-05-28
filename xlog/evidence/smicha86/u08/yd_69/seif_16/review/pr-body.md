# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_16`
- Branch: `encode/smicha86/u08/yd-69/seif-16`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_16/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:16`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_16_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:16` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:16` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_16_salting_requires_drainage_surface` | `YD 69:16` | Mechaber requires a salting setup that lets liquid drain immediately. | salting_drainage_surface_requirement | no |
| `claim_yd_69_16_rema_planed_board_exception_and_precautions` | `YD 69:16` | Rema defines the planed-board exception, unplaned-board incline requirement, open-hole and ground boundaries, straw or shavings precaution, and post-facto relief. | drainage_surface_boundary_and_post_fact_relief | no |
| `claim_yd_69_16_nonperforated_salted_vessel_hot_food_restricted` | `YD 69:16` | Mechaber restricts hot-food use of a vessel used for salting without drainage holes. | nonperforated_salted_vessel_hot_food_restriction | no |
| `claim_yd_69_16_hot_food_after_use_remedies` | `YD 69:16` | Rema records remedies for dry hot food and hot liquid used in the non-perforated salted vessel. | hot_food_remedy_dry_klipah_liquid_sixty | no |
| `claim_yd_69_16_cold_use_requires_washing` | `YD 69:16` | The seif records a cold-use washing restriction and a food-washing remedy if used without that washing. | cold_food_washing_restriction | no |
| `claim_yd_69_16_reuse_after_perforating_or_salted_washed_meat` | `YD 69:16` | Rema permits reuse after perforating and permits already-salted washed meat placement even without perforating. | reuse_after_perforating_or_salted_washed_meat | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_16.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_16/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_16/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | local boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_16.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies valid drainage salting surfaces, planed-board permission, non-perforated salted vessel hot-food restriction, hot-food remedies, cold-use washing, and reuse allowances. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies unrelated or incomplete cases do not trigger the slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates unplaned-board incline, planed-board, ground-blocked perforated-vessel, post-facto precaution, and liquid hot-food sixty boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the planed-board and precaution clause is represented as a local exception without asserting unsupported conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, exception, and conflict queries are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_16/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_16/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_16/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_16/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_16/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_16/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_16/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The drainage-surface salting requirement is faithful.
- [ ] The Rema planed-board, unplaned incline, open holes, ground, straw-shavings, and post-facto boundaries are faithful.
- [ ] The non-perforated salted vessel hot-food restriction is faithful.
- [ ] The dry hot food klipah and liquid sixty remedies are faithful.
- [ ] The cold-use washing restriction and food-washing remedy are faithful.
- [ ] The reuse after perforating and already salted washed meat clauses are faithful.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_16"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
