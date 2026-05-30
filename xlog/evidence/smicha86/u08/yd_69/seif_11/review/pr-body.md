# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_11`
- Branch: `encode/smicha86/u08/yd-69/seif-11-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_11/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/225
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:11`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:11` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:11 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:11` | `xlog/evidence/smicha86/u08/yd_69/seif_11/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_11_unsalted_cooked_requires_sixty` | `YD 69:11` | Mechaber requires sixty against meat that was cooked without prior salting. | unsalted_cooked_requires_sixty | no |
| `claim_yd_69_11_sixty_permits_everything` | `YD 69:11` | Mechaber permits everything in the pot when there is sixty against the meat cooked without salting. | sixty_permits_all | no |
| `claim_yd_69_11_rema_piece_forbidden_custom` | `YD 69:11` | Rema says the custom is to forbid the unsalted cooked piece itself even when there is sixty against it. | rema_piece_forbidden_custom | no |
| `claim_yd_69_11_rema_pressing_need_leniency` | `YD 69:11` | Rema allows relying on lenient opinions for pressing need, including Shabbat honor or guests. | pressing_need_leniency | no |
| `claim_yd_69_11_improper_salting_as_unsalted` | `YD 69:11` | Rema treats improperly salted meat as unsalted. | improper_salting_as_unsalted | no |
| `claim_yd_69_11_three_days_unsalted_as_unsalted_and_sixty` | `YD 69:11` | Rema treats meat left three days without salting as unsalted even after later salting, and requires sixty against it if cooked. | three_days_unsalted_status_and_sixty | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_11.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_11/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_11/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_11.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Unsalted-cooked meat, sixty-against-meat permission, Rema custom prohibition, pressing-need leniency, improper salting status, and three-day unsalted status produce expected outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing unsalted cooking, meat status, or improper three-day conditions do not trigger YD 69:11 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the no-sixty requirement, ordinary custom prohibition with sixty, and guests/Shabbat exception boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the pressing-need exception to the Rema custom and the conflict boundaries between Mechaber permission, Rema custom, and Rema leniency. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exception, and conflict boundaries are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_11/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_11/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_11/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_11/explain/*.json`
- Runtime note: current `xlog run --stats` evidence shows the local union/materialization path dominates runtime for this slice's scenarios.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_11/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The unsalted-cooked meat sixty requirement is faithful.
- [ ] The sixty-against-meat permission is faithful.
- [ ] Rema's custom to forbid the piece itself is faithful.
- [ ] Rema's pressing-need/Shabbat/guests leniency is faithful.
- [ ] The improperly salted meat status is faithful.
- [ ] The three-days-unsalted status and cooked-sixty requirement are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_11"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
