# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_6`
- Branch: `encode/smicha86/u08/yd-70/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_6/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:6` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:6` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_6_osrim_absorbing_piece_forbidden` | `YD 70:6` | Some forbid unsalted or blood-spent meat contacting meat still expelling blood because it absorbs what the other releases. | forbidding_view_absorption | no |
| `claim_yd_70_6_later_salting_releases_absorbed_blood` | `YD 70:6` | Later salting permits because it releases absorbed blood. | lenient_view_later_salting | no |
| `claim_yd_70_6_all_case_leniency` | `YD 70:6` | A broader lenient view permits the case in all circumstances. | lenient_view_all_cases | no |
| `claim_yd_70_6_lchatchila_follow_osrim` | `YD 70:6` | Initially one should follow the forbidding view. | lchatchila_practical_rule | no |
| `claim_yd_70_6_rema_custom_forbids_spent_with_not_done` | `YD 70:6` | Rema records a bedieved custom to forbid a blood-and-tzir-spent piece with meat not done salting. | rema_custom_forbidding | no |
| `claim_yd_70_6_rema_tzir_twenty_four_hour_custom` | `YD 70:6` | Rema records the custom that tzir emission continues for twenty-four hours and contact in that period does not forbid. | rema_twenty_four_hour_tzir_custom | no |
| `claim_yd_70_6_rema_no_great_loss_after_twelve` | `YD 70:6` | Without great loss, the case is forbidden after twelve hours. | rema_no_great_loss_boundary | no |
| `claim_yd_70_6_rema_before_twelve_no_stringency` | `YD 70:6` | Before twelve hours no stringency is imposed. | rema_before_twelve_boundary | no |
| `claim_yd_70_6_rema_unsalted_tzir_permitted` | `YD 70:6` | Unsalted meat in tzir is permitted because its own blood release expels what was absorbed. | rema_unsalted_tzir_leniency | no |
| `claim_yd_70_6_rema_not_done_tzir_not_full_day_permitted` | `YD 70:6` | Meat not done salting that fell into tzir is permitted if it did not soak a full day. | rema_not_done_tzir_leniency | no |
| `claim_yd_70_6_rema_done_tzir_some_forbid` | `YD 70:6` | Some forbid meat that completed required salting and then fell into tzir. | rema_done_tzir_forbidding | no |
| `claim_yd_70_6_rema_great_loss_within_twelve_wash_resalt` | `YD 70:6` | For great loss, within the twelve-hour tzir-release period, washing and re-salting permits. | rema_great_loss_remediation | no |
| `claim_yd_70_6_rema_before_required_time_wash_resalt` | `YD 70:6` | If it fell into tzir before completing required salting, wash and re-salt. | rema_wash_resalt_requirement | no |
| `claim_yd_70_6_rema_salted_without_prior_washing_bedieved` | `YD 70:6` | Re-salting after falling into tzir without prior washing is permitted bedieved. | rema_bedieved_no_prior_wash | no |
| `claim_yd_70_6_rema_actual_blood_on_salting_meat_forbidden` | `YD 70:6` | Actual blood during salting forbids and is outside the tzir expulsion leniencies. | rema_actual_blood_exception | no |
| `claim_yd_70_6_rema_tzir_submerged_only_immediate` | `YD 70:6` | Only the submerged part is forbidden, immediately; the part above tzir is permitted. | rema_submerged_part_boundary | no |
| `claim_yd_70_6_rema_ground_and_nonperforated_like_tzir` | `YD 70:6` | Tzir on ground and contact with a non-perforated-vessel forbidden piece are treated like tzir. | rema_tzir_equivalence_cases | no |
| `claim_yd_70_6_rema_safek_tzir_water_permitted` | `YD 70:6` | Doubt whether the liquid is tzir or water is permitted because tzir is rabbinic. | rema_safek_derabbanan_leniency | no |
| `claim_yd_70_6_rema_water_mixture_not_roseiach` | `YD 70:6` | Even a little water removes tzir's roseiach status and prevents forbidding. | rema_water_mixture_boundary | no |
| `claim_yd_70_6_rema_kavush_yd105_pointer` | `YD 70:6` | Soaking/kavush laws are referred to YD 105. | cross_reference_pointer | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_6.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_6/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the forbidding view, lenient views, lchatchila rule, Rema tzir timing, loss posture, wash/resalt, actual blood, submerged-only boundary, equivalence cases, safek, water mixture, and kavush pointer. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies safek/water-mixture and missing salting-time conditions do not produce forbidden outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies after-twelve vs before-twelve and submerged vs above-tzir boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the source disputes and practical exception boundaries are explicit. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority contexts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_6/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_6/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_6/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_6/regression-summary.yaml`
- Regression result: 146 target prior slices, 146 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_6/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The base absorbing-piece dispute is faithful.
- [ ] The Rema tzir-emission timing and twelve-hour/no-great-loss boundary are faithful.
- [ ] The unsalted/not-completed/completed-salting tzir cases are separated correctly.
- [ ] The great-loss wash/resalt and bedieved no-prior-wash rules are faithful.
- [ ] Actual blood is correctly excluded from the tzir leniencies.
- [ ] The submerged-only, ground/vessel, non-perforated-vessel contact, safek, water-mixture, and YD 105 pointer cases are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
