# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_17`
- Branch: `encode/smicha86/u08/yd-69/seif-17`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_17/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:17`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_17_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:17` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:17` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_17_perforated_vessel_hot_food_permitted` | `YD 69:17` | Mechaber permits hot-food use in the perforated salting vessel. | perforated_salted_vessel_hot_food_permission | no |
| `claim_yd_69_17_some_forbid_hot_food` | `YD 69:17` | A stricter view forbids hot-food use in the perforated salting vessel. | stricter_hot_food_view | no |
| `claim_yd_69_17_rema_lechatchila_caution_bedieved_permitted` | `YD 69:17` | Rema records initial caution while permitting post-facto use. | lechatchila_caution_bedieved_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_17.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_17/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_17/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_17.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies perforated-vessel hot-food permission, stricter boiling-hot prohibition, Rema lechatchila caution, and Rema bedieved permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies non-perforated, cold, clean-vessel, and incomplete lechatchila cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates hot from boiling-hot conditions and lechatchila from bedieved use contexts. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the Mechaber permissive claim and stricter view are represented as an authority-boundary conflict, without unsupported exceptions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, conflict, and exception queries are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_17/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_17/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_17/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_17/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_17/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_17/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_17/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The perforated-vessel hot-food permission is faithful.
- [ ] The stricter hot-food prohibition is faithfully represented.
- [ ] The Rema lechatchila caution is faithful.
- [ ] The Rema bedieved permission is faithful.
- [ ] The conflict boundary between the permissive and stricter views is acceptable.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_17"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
