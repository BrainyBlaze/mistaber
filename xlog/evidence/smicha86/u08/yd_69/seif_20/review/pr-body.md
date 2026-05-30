# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_20`
- Branch: `encode/smicha86/u08/yd-69/seif-20-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_20/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/234
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:20`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:20` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:20 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:20` | `xlog/evidence/smicha86/u08/yd_69/seif_20/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_20_post_salting_tzir_vessel_permitted` | `YD 69:20` | Mechaber permits required-time salted meat placed unwashed into a non-perforated vessel that fills with tzir. | post_salting_tzir_vessel_permitted | no |
| `claim_yd_69_20_fell_into_after_salting_tzir_permitted` | `YD 69:20` | Mechaber permits meat that fell into tzir produced after the meat already completed the required salting time. | fell_into_after_salting_tzir_permitted | no |
| `claim_yd_69_20_strict_view_forbids_both_initially` | `YD 69:20` | A stricter view forbids both post-salting tzir cases for initial practice. | strict_view_forbids_both_initially | no |
| `claim_yd_69_20_rema_klipah_custom_for_tzir_part` | `YD 69:20` | Rema records the custom to require klipah for the portion lying in tzir while permitting the portion outside the tzir. | rema_klipah_custom_for_tzir_part | no |
| `claim_yd_69_20_rema_tzir_vessel_forbidden` | `YD 69:20` | Rema forbids the vessel into which the tzir fell. | rema_tzir_vessel_forbidden | no |
| `claim_yd_69_20_rema_dirty_dairy_vessel_forbids_meat` | `YD 69:20` | Rema forbids meat contacting tzir in a dirty dairy vessel because post-salting tzir is treated as hot. | rema_dirty_dairy_vessel_forbids_meat | no |
| `claim_yd_69_20_rema_great_loss_mitzvah_leniency` | `YD 69:20` | Rema permits leniency for great loss plus mitzvah-meal need by not treating post-salting tzir as hot. | rema_great_loss_mitzvah_leniency | no |
| `claim_yd_69_20_wash_before_eating_and_knife_kashering` | `YD 69:20` | Mechaber requires thorough washing before eating and requires kashering a knife used to cut before washing. | wash_before_eating_and_knife_kashering | no |
| `claim_yd_69_20_rema_cut_after_salting_permitted` | `YD 69:20` | Rema permits cutting with a knife after the required salting time, while requiring knife washing or insertion in earth if tzir dried on it. | rema_cut_after_salting_permitted | no |
| `claim_yd_69_20_cut_before_salting_time_wash_and_resalt` | `YD 69:20` | Rema treats cutting before the required salting time as a visible-blood-on-meat issue remediated by washing the cut area and salting again. | cut_before_salting_time_wash_and_resalt | no |
| `claim_yd_69_20_preservation_requires_wash_and_resalt` | `YD 69:20` | Preservation salting requires washing after proper blood-removal salting, then a second preservation salting even in a non-perforated vessel. | preservation_requires_wash_and_resalt | no |
| `claim_yd_69_20_roast_without_postwash_boundary` | `YD 69:20` | Immediate roasting after salting may proceed without post-washing, but meat that lingered in its salt requires thorough washing before roasting. | roast_without_postwash_boundary | no |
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
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_20.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers tzir, klipah, vessel, dirty dairy vessel, great-loss mitzvah, knife, preservation, and roasting outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms incomplete salting, clean-vessel, knife-without-cut, and roast-without-salting cases do not trigger YD 69:20 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates in-tzir/outside-tzir, dirty-vessel/leniency, knife-cutting, and roasting boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema limits, strict view, dirty dairy leniency, knife, and roast boundaries as review-visible exceptions/conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_20/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_20/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_20/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_20/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_20/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The post-salting tzir permissions and strict initial-practice concern are faithful.
- [ ] Rema's klipah custom and outside-tzir boundary are faithful.
- [ ] The tzir vessel and dirty dairy vessel outcomes are faithful.
- [ ] The great-loss mitzvah leniency is faithful.
- [ ] The knife-cutting and washing boundaries are faithful.
- [ ] The preservation-salting and roasting boundaries are faithful.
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
