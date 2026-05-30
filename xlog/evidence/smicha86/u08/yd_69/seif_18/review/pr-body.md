# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_18`
- Branch: `encode/smicha86/u08/yd-69/seif-18-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_18/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/232
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:18`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:18` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:18 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:18` | `xlog/evidence/smicha86/u08/yd_69/seif_18/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_18_brine_portion_forbidden_even_roast` | `YD 69:18` | Mechaber forbids the brine-contact portion of meat salted in a non-perforated vessel after the boil-time wait, even for roasting. | brine_portion_forbidden_even_roast | no |
| `claim_yd_69_18_outside_brine_requires_klipah` | `YD 69:18` | Mechaber limits the outside-brine portion to a klipah removal requirement, even for fatty meat. | outside_brine_requires_klipah | no |
| `claim_yd_69_18_rema_custom_forbids_whole_touching_piece` | `YD 69:18` | Rema records the custom to forbid the whole lower piece touching brine once visible brine forms, even outside the brine and even after light salting or a short wait. | rema_custom_forbids_whole_touching_piece | no |
| `claim_yd_69_18_rema_upper_pieces_permitted` | `YD 69:18` | Rema permits upper pieces salted with the lower piece when they are not the lower brine-touching piece. | upper_pieces_permitted | no |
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
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_18.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers brine-contact prohibition, outside-brine klipah, Rema's whole-piece custom, and upper-piece permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms perforated-vessel, non-meat, missing-brine/wait, and incomplete upper-piece cases do not trigger YD 69:18 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates brine-contact from outside-brine, Mechaber klipah from Rema custom, and lower brine-touching from upper pieces. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema's custom and upper-piece permission as review-visible exceptions and the klipah/whole-piece tension as a conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_18/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_18/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_18/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_18/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_18/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The brine-contact prohibition after the boil-time wait is faithful.
- [ ] The outside-brine klipah boundary is faithful.
- [ ] Rema's custom forbidding the lower brine-touching piece is faithful.
- [ ] Rema's upper-piece permission is faithful.
- [ ] The exception and conflict boundaries are acceptable.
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
