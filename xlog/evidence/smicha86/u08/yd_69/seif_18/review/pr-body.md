# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_18`
- Branch: `encode/smicha86/u08/yd-69/seif-18`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_18/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:18`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_18_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:18` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:18` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_18_brined_part_forbidden_after_boiling_time` | `YD 69:18` | Mechaber forbids the brine-submerged part after the boiling-time threshold, even for roasting. | brined_part_forbidden_after_threshold | no |
| `claim_yd_69_18_outside_brine_requires_klipah` | `YD 69:18` | Mechaber limits the outside-brine part to a klipah removal requirement. | outside_brine_klipah_boundary | no |
| `claim_yd_69_18_rema_whole_piece_forbidden_custom` | `YD 69:18` | Rema records the custom to forbid the whole piece touching the brine once brine is visible. | rema_whole_touching_piece_stringency | no |
| `claim_yd_69_18_rema_upper_pieces_permitted` | `YD 69:18` | Rema permits other pieces salted above the brined piece. | upper_pieces_permitted_boundary | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_18.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_18/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_18/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_18.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies brined-part prohibition, outside-brine klipah boundary, Rema whole-piece custom, and upper-piece permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies perforated-vessel, missing-threshold, no-visible-brine, and unrelated hot-food cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the boiling-time threshold, Rema short visible-brine threshold, and upper-piece permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the Mechaber klipah boundary and Rema whole-piece custom are represented as an authority-boundary conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, and conflict queries are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_18/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_18/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_18/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_18/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_18/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_18/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_18/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The brine-submerged part prohibition is faithful.
- [ ] The outside-brine klipah boundary is faithful.
- [ ] The Rema whole-piece custom is faithful.
- [ ] The upper-piece permission is faithful.
- [ ] The conflict boundary between Mechaber and Rema is acceptable.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_18"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
