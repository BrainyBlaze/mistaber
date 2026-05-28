# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_20`
- Branch: `encode/smicha86/u08/yd-69/seif-20`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_20/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:20`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_20_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:20` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:20` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_20_unwashed_meat_in_post_salting_brine_permitted` | `YD 69:20` | Mechaber permits required-time salted meat that remains unwashed when it is put into post-salting brine. | post_salting_brine_contact_permission | no |
| `claim_yd_69_20_fallen_into_post_salting_brine_permitted` | `YD 69:20` | Mechaber permits meat that falls into post-salting brine after the required salting time. | fallen_into_post_salting_brine_permission | no |
| `claim_yd_69_20_lechatchila_concern_for_forbidding_opinion` | `YD 69:20` | A stricter opinion forbids the post-salting brine cases and is considered lechatchila. | lechatchila_stricter_post_salting_brine_boundary | no |
| `claim_yd_69_20_rema_klipah_for_brine_submerged_custom` | `YD 69:20` | Rema records the custom that the part submerged in tzir requires klipah. | rema_submerged_brine_klipah_custom | no |
| `claim_yd_69_20_outside_brine_permitted_custom` | `YD 69:20` | Rema permits the part outside the tzir. | rema_outside_brine_permission | no |
| `claim_yd_69_20_brine_vessel_forbidden` | `YD 69:20` | Rema forbids the vessel into which the tzir fell. | rema_brine_vessel_restriction | no |
| `claim_yd_69_20_dirty_dairy_vessel_forbids_meat` | `YD 69:20` | Rema forbids meat in post-salting tzir when a dirty dairy vessel is involved. | rema_dirty_dairy_vessel_hot_brine_restriction | no |
| `claim_yd_69_20_great_loss_mitzvah_leniency` | `YD 69:20` | Rema allows leniency for great loss plus mitzvah need after the required salting time. | rema_great_loss_mitzvah_heat_leniency | no |
| `claim_yd_69_20_wash_before_eating_and_knife_kashering` | `YD 69:20` | The seif requires washing before eating and requires kashering a knife used before washing. | washing_and_pre_wash_knife_requirement | no |
| `claim_yd_69_20_rema_knife_cutting_permission` | `YD 69:20` | Rema permits knife cutting after the salting time and requires cleaning the knife afterward. | rema_after_salting_knife_permission | no |
| `claim_yd_69_20_cut_before_salting_wash_resalt` | `YD 69:20` | Rema treats a pre-completion cut as a surface-blood issue remedied by washing and re-salting the cut face. | rema_cut_surface_wash_resalt_remedy | no |
| `claim_yd_69_20_preservation_resalting` | `YD 69:20` | The seif permits preservation re-salting after a proper first salting and washing. | preservation_resalting_after_washing | no |
| `claim_yd_69_20_roasting_without_washing_boundary` | `YD 69:20` | The seif distinguishes immediate roasting without washing from meat left in salt, which requires washing before roasting. | roasting_without_post_washing_boundary | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_20.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_20/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_20/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_20.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies post-salting brine permissions, Rema custom boundaries, knife rules, preservation re-salting, and roasting boundary. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies missing salting-time, brine, dirty-vessel, mitzvah-need, unwashed, and initial-perforated conditions do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies submerged/outside-brine, great-loss-plus-mitzvah, dirty-dairy, and immediate-roast versus left-in-salt distinctions. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the encoded authority boundaries and exception-like leniency boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, and conflicts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_20/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_20/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_20/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_20/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_20/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_20/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_20/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The post-salting brine permissions are faithful.
- [ ] The lechatchila stricter opinion and Rema klipah custom are faithfully represented.
- [ ] The outside-brine permission and brine-vessel restriction are faithful.
- [ ] The dirty-dairy-vessel restriction and great-loss-plus-mitzvah leniency are faithful.
- [ ] The washing-before-eating and knife-cutting rules are faithful.
- [ ] The preservation re-salting and roasting boundaries are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_20"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
