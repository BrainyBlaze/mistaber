# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_6`
- Branch: `encode/smicha86/u08/yd-70/seif-6-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_6/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/241
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:6` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:6 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:6` | `xlog/evidence/smicha86/u08/yd_70/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_6_strict_forbids_unsalted_or_spent_blood_with_active_salted` | `YD 70:6` | Strict view forbids contact between unsalted or blood-expended meat and salted meat still expelling blood. | strict_absorbing_contact_prohibition | no |
| `claim_yd_70_6_absorption_reason` | `YD 70:6` | The reason is absorption from the actively expelling neighboring meat. | absorption_reason | no |
| `claim_yd_70_6_subsequent_salting_permits` | `YD 70:6` | A permissive view allows later salting to expel absorbed blood. | later_salting_permission | no |
| `claim_yd_70_6_all_cases_permitted_view` | `YD 70:6` | A broader permissive view permits the listed contact cases. | broad_permissive_view | no |
| `claim_yd_70_6_lchatchila_follow_strict` | `YD 70:6` | Lechatchila, one follows the strict forbidding view. | lchatchila_strict_practice | no |
| `claim_yd_70_6_rema_custom_forbids_spent_blood_tzir_with_incomplete_salted` | `YD 70:6` | Rema records the custom to forbid spent-blood-and-tzir meat contacting meat still in salting. | rema_custom_forbids_spent_tzir_contact | no |
| `claim_yd_70_6_tzir_twenty_four_hour_custom_permits_touch` | `YD 70:6` | Rema records the custom that meat within the twenty-four-hour tzir-emission window is not forbidden by such contact. | tzir_emission_window_custom_permission | no |
| `claim_yd_70_6_no_great_loss_after_twelve_forbidden_before_twelve_not_stringent` | `YD 70:6` | No-great-loss cases are forbidden after twelve hours, but before twelve there is no stringency. | twelve_hour_loss_boundary | no |
| `claim_yd_70_6_unsalted_into_tzir_not_forbidden_before_full_day` | `YD 70:6` | Unsalted meat falling into tzir is not forbidden before full-day soaking because it expels absorbed matter with its own blood. | unsalted_tzir_absorption_release | no |
| `claim_yd_70_6_incomplete_salted_into_tzir_permitted_before_full_day` | `YD 70:6` | Meat not yet salted the required time may be permitted after falling into tzir if not soaked a full day. | incomplete_salting_tzir_permission | no |
| `claim_yd_70_6_completed_salting_into_tzir_forbidden_some` | `YD 70:6` | Some forbid meat that completed salting and then fell into tzir. | completed_salting_tzir_forbidden | no |
| `claim_yd_70_6_great_loss_within_twelve_permitted_wash_resalt` | `YD 70:6` | Great loss permits the completed-salting tzir case within twelve hours through washing and resalting. | great_loss_wash_resalt_exception | no |
| `claim_yd_70_6_tzir_fall_resalt_without_wash_bedieved` | `YD 70:6` | Falling into tzir before salting completion requires wash/resalt; resalting without washing is bedieved permitted. | wash_resalt_and_bedieved_boundary | no |
| `claim_yd_70_6_blood_in_kind_during_salting_forbidden` | `YD 70:6` | Blood-in-kind during salting forbids the meat and is not treated like tzir. | blood_in_kind_exception | no |
| `claim_yd_70_6_tzir_submerged_part_forbidden_above_permitted` | `YD 70:6` | Only the submerged part is forbidden immediately; the part above tzir remains permitted. | submerged_tzir_boundary | no |
| `claim_yd_70_6_ground_tzir_and_nonperforated_contact_as_tzir` | `YD 70:6` | Ground tzir and contact with a forbidden non-perforated-vessel piece are treated as tzir contact. | tzir_equivalence_cases | no |
| `claim_yd_70_6_doubt_tzir_or_water_permitted` | `YD 70:6` | Doubt whether liquid is tzir or water is permitted because tzir is rabbinic. | rabbinic_doubt_leniency | no |
| `claim_yd_70_6_tzir_mixed_water_not_hot` | `YD 70:6` | Tzir mixed with even a little water is no longer hot and does not forbid. | water_dilution_boundary | no |
| `claim_yd_70_6_soaked_meat_cross_ref_105` | `YD 70:6` | Soaked-meat law is deferred to YD 105. | soaked_meat_cross_reference | no |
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
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers strict/permissive contact, Rema tzir timing, loss, blood-in-kind, submerged, doubt, dilution, and cross-reference outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms plain water/no-tzir and completed salting without tzir contact do not trigger YD 70:6 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates after/before twelve and submerged/above-tzir boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-visible strict/permissive, Rema custom, great-loss, doubt, and dilution boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_6/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_6/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_6/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Strict and permissive contact views are distinguished faithfully.
- [ ] Rema's tzir timing and no-great-loss/twelve-hour boundaries are faithful.
- [ ] Great-loss wash/resalt and bedieved boundaries are represented without overclaiming.
- [ ] Blood-in-kind is distinguished from tzir.
- [ ] Submerged versus above-tzir and water/doubt boundaries are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s70_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
