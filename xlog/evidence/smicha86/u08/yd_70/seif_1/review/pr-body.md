# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_1`
- Branch: `encode/smicha86/u08/yd-70/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_1/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:1` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:1` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_1_stacked_meat_salting_permitted` | `YD 70:1` | Mechaber permits salting many meat pieces stacked together. | stacked_meat_salting_permission | no |
| `claim_yd_70_1_accumulated_brine_between_meat_permitted` | `YD 70:1` | Mechaber permits the stacked-meat case even when brine accumulates between pieces. | accumulated_brine_permission | no |
| `claim_yd_70_1_species_scope_meat_with_meat` | `YD 70:1` | Mechaber applies the stacked-meat permission across meat species, including poultry with animal meat. | meat_species_scope | no |
| `claim_yd_70_1_rema_concave_piece_invert_lechatchila` | `YD 70:1` | Rema requires lechatchila inversion for a concave meat piece so blood drains. | concave_piece_lechatchila_custom | no |
| `claim_yd_70_1_rema_concave_piece_bedieved_no_concern` | `YD 70:1` | Rema does not invalidate a concave piece bedieved when it was not inverted. | concave_piece_bedieved_permission | no |
| `claim_yd_70_1_second_salting_permitted` | `YD 70:1` | Rema permits meat salted twice. | repeated_salting_permission | no |
| `claim_yd_70_1_meat_with_fish_salting_forbidden` | `YD 70:1` | Mechaber forbids salting meat or poultry together with fish. | meat_fish_salting_prohibition | no |
| `claim_yd_70_1_poultry_permitted_fish_requires_klipah` | `YD 70:1` | Mechaber permits the poultry after fish-poultry salting but requires klipah from the fish. | bedieved_fish_poultry_outcomes | no |
| `claim_yd_70_1_fish_with_scales_permitted` | `YD 70:1` | Mechaber permits fish salted with poultry when the scales remained on. | scales_permission | no |
| `claim_yd_70_1_rema_fish_without_scales_sixty_custom` | `YD 70:1` | Rema custom forbids unscaled fish without sixty against the poultry, but permits scaled fish. | rema_sixty_custom_for_unscaled_fish | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies stacked meat salting, accumulated brine, meat-species scope, concave-piece bedieved, second salting, fish-poultry outcomes, and Rema sixty/scales outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies non-salting, non-stacked, meat-only, non-fish, non-concave, and missing-ratio cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies lechatchila concave inversion, bedieved no-concern status, initial fish-meat salting prohibition, scales, klipah, and sixty boundaries remain distinct. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the Rema sixty custom is represented as an authority conflict with the Mechaber fish klipah remedy and that the scaled-fish exception remains present. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, conflict, and exception provenance are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_1/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The stacked meat salting permission is faithful.
- [ ] The accumulated brine and meat-species scope are faithful.
- [ ] The concave-piece lechatchila and bedieved Rema distinctions are faithful.
- [ ] The second-salting permission is faithful.
- [ ] The meat/fish salting prohibition and bedieved poultry/fish outcomes are faithful.
- [ ] The scaled-fish and unscaled-fish sixty custom boundaries are faithful.
- [ ] The represented authority conflict and exception boundaries are acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
