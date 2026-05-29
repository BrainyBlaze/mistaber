# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_2`
- Branch: `encode/smicha86/u08/yd-69/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_2/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/216
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:2` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all `claim_yd_69_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:2` | `xlog/evidence/smicha86/u08/yd_69/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary for claim splitting | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_2_salted_unwashed_requires_wash_and_resalt` | `YD 69:2` | Mechaber requires washing and re-salting meat that was salted before prior washing. | salted_unwashed_repair_requirement | no |
| `claim_yd_69_2_some_forbid_salted_unwashed` | `YD 69:2` | A strict view forbids salted-unwashed meat rather than allowing repair. | strict_view_salted_unwashed_prohibition | no |
| `claim_yd_69_2_rema_custom_forbids_even_weak_or_short_salting` | `YD 69:2` | Rema records the custom to forbid salted-unwashed meat, including weak or short salting. | rema_custom_salted_unwashed_prohibition | no |
| `claim_yd_69_2_great_loss_permits_salted_unwashed` | `YD 69:2` | Great loss creates a permission exception to the Rema custom prohibition. | great_loss_exception | no |
| `claim_yd_69_2_slight_prior_rinse_permits_bedieved` | `YD 69:2` | A slight pre-salting rinse permits the meat after the fact. | slight_prior_rinse_bedieved_permission | no |
| `claim_yd_69_2_sixty_against_surface_blood_permits` | `YD 69:2` | Sixty-to-one against the surface blood permits the piece. | sixty_against_surface_blood_permission | no |
| `claim_yd_69_2_unwashed_piece_salted_with_others_others_permitted` | `YD 69:2` | Other pieces salted together with an unwashed piece remain permitted. | other_pieces_permission | no |
| `claim_yd_69_2_unwashed_piece_salted_with_others_unwashed_piece_forbidden` | `YD 69:2` | The unwashed piece itself is forbidden when salted with other pieces. | unwashed_piece_prohibition | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_2/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching salted-unwashed repair, strict prohibition, Rema custom, weak/short salting, great-loss, slight-rinse, and sixty-against-blood cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Washed-before-salting, unsalted-unwashed, slight-rinse without bedieved context, and mixed pieces without identity do not trigger YD 69:2 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Distinguishes other pieces from the unwashed piece and covers the post-salt repair-attempt edge. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records repairability dispute and Rema custom exceptions for great loss and sixty-against-blood. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exception facts, conflict facts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_2/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_2/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber wash-and-resalt repair is faithful.
- [ ] The yesh-osrim strict prohibition is represented accurately.
- [ ] Rema custom forbidding salted-unwashed meat, including weak and short salting, is faithful.
- [ ] Great-loss, slight-rinse, and sixty-against-blood permissions are faithful.
- [ ] Other-piece permission and unwashed-piece prohibition are distinguished correctly.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
