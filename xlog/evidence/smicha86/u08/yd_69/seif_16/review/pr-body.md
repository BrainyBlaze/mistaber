# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_16`
- Branch: `encode/smicha86/u08/yd-69/seif-16-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_16/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/230
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:16`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:16` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:16 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:16` | `xlog/evidence/smicha86/u08/yd_69/seif_16/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_16_meat_salted_only_on_drainage_surface` | `YD 69:16` | Mechaber requires salting meat only on a drainage-capable surface: perforated vessel, straw or shavings, or an immediate-draining slope. | salting_requires_drainage_surface | no |
| `claim_yd_69_16_rema_smooth_board_no_slope_needed` | `YD 69:16` | Rema permits salting on a smooth planed board without an incline when water flows off it. | smooth_board_no_slope_needed | no |
| `claim_yd_69_16_rema_unplaned_board_requires_slope` | `YD 69:16` | Rema requires an incline for an unplaned board so that water flows away. | unplaned_board_requires_slope | no |
| `claim_yd_69_16_rema_hole_precautions_lechatchila` | `YD 69:16` | Rema records lechatchila hole precautions for a perforated salting vessel: open holes, not placed on the ground, and straw or shavings to prevent blockage. | perforated_vessel_hole_precautions | no |
| `claim_yd_69_16_rema_bedieved_hole_precautions_no_concern` | `YD 69:16` | Rema says omitted hole precautions do not create concern post facto. | bedieved_hole_precautions_no_concern | no |
| `claim_yd_69_16_nonperforated_vessel_forbidden_hot_use` | `YD 69:16` | Mechaber forbids hot use of a vessel in which meat was salted without perforation. | nonperforated_vessel_forbidden_hot_use | no |
| `claim_yd_69_16_rema_hot_dry_requires_klipah` | `YD 69:16` | Rema requires removing a klipah when a dry hot item was used in the non-perforated salting vessel. | hot_dry_use_requires_klipah | no |
| `claim_yd_69_16_rema_hot_liquid_requires_sixty` | `YD 69:16` | Rema requires sixty against the vessel's klipah when liquid was used in the non-perforated salting vessel. | hot_liquid_use_requires_sixty | no |
| `claim_yd_69_16_cold_use_requires_washing` | `YD 69:16` | Mechaber records the view that cold use of the vessel requires prior washing, and food used without that washing must itself be washed. | cold_use_requires_washing | no |
| `claim_yd_69_16_rema_reuse_after_holes_or_salted_washed_meat` | `YD 69:16` | Rema permits reusing the vessel for salting after piercing it, and permits placing already-salted-and-washed meat in it even without piercing. | reuse_after_holes_or_salted_washed_meat | no |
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
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_16.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers drainage-capable salting surfaces, Rema board and hole precautions, non-perforated-vessel use consequences, and reuse permissions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms non-meat, non-draining, non-salted, clean-vessel, washed-cold-use, and unrepaired raw-meat cases do not trigger YD 69:16 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates smooth board from unplaned board, lechatchila precautions from bedieved no-concern, and ground placement from ordinary perforation. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records smooth-board, bedieved, and repaired-vessel clauses as review-visible boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_16/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_16/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_16/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_16/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_16/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Drainage-surface salting requirements are faithful.
- [ ] Rema's smooth-board and unplaned-board boundaries are faithful.
- [ ] Rema's hole-precaution and bedieved clauses are faithful.
- [ ] Non-perforated-vessel hot, dry-hot, liquid-hot, and cold-use consequences are faithful.
- [ ] Reuse after holes or after meat was salted and washed is faithful.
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
