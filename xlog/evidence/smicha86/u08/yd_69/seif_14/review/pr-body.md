# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_14`
- Branch: `encode/smicha86/u08/yd-69/seif-14-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_14/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/228
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:14`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:14` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:14 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:14` | `xlog/evidence/smicha86/u08/yd_69/seif_14/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_14_unsalted_three_day_piece_nullified_in_majority` | `YD 69:14` | Mechaber rules that a three-day unsalted meat piece mixed with other pieces is nullified in the majority. | three_day_unsalted_piece_nullified_in_majority | no |
| `claim_yd_69_14_all_mixed_pieces_may_be_cooked` | `YD 69:14` | Mechaber permits cooking all pieces after the three-day unsalted piece is nullified in the majority. | all_mixed_pieces_may_be_cooked | no |
| `claim_yd_69_14_honorable_piece_still_nullified` | `YD 69:14` | Mechaber applies the nullification and cooking permission even when the forbidden piece was fit to be served honorably. | honorable_piece_boundary_does_not_block_nullification | no |
| `claim_yd_69_14_rema_cooked_unsalted_piece_mixed_same_rule` | `YD 69:14` | Rema applies the same majority-nullification permission to a piece cooked without salting that later mixed with other pieces. | cooked_unsalted_piece_mixed_afterward_same_rule | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_14.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_14/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_14/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_14.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Three-day unsalted piece mixed into a permissible majority is nullified; all pieces may be cooked; honorable-piece and Rema cooked-without-salting cases are covered. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Unmixed pieces, absent majority, salted pieces, unmixed cooked-without-salting pieces, and non-meat do not trigger YD 69:14 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates majority-present from majority-absent and confirms the honorable-piece boundary remains permitted. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the honorable-piece clause as an exception and review-visible boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exception, and boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_14/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_14/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_14/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_14/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_14/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Majority nullification for the three-day unsalted piece is faithful.
- [ ] Permission to cook all pieces is faithful.
- [ ] The fit-to-honor boundary is faithful.
- [ ] Rema's cooked-without-salting mixed-afterward gloss is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_14"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
