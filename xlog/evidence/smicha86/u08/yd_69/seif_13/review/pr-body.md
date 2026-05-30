# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_13`
- Branch: `encode/smicha86/u08/yd-69/seif-13-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_13/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/227
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:13`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:13` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:13 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:13` | `xlog/evidence/smicha86/u08/yd_69/seif_13/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_13_soaking_within_three_days_allows_delay` | `YD 69:13` | Mechaber permits extending the unsalted holding period when meat was soaked in water within the initial three days. | soaking_within_three_days_resets_delay_window | no |
| `claim_yd_69_13_second_delay_less_half_hour` | `YD 69:13` | Mechaber limits the renewed holding window to three further days minus half an hour. | renewed_window_less_half_hour | no |
| `claim_yd_69_13_doubt_salted_within_three_days_permitted` | `YD 69:13` | Rema permits salted meat when the only doubt is whether salting happened within the three-day window. | doubt_salted_within_three_days_permitted | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_13.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_13/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_13/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_13.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Soaking within three days produces a renewed holding-window permission and less-half-hour limit; salted doubt produces permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Soaking after three days, no soak, full renewed three-day delay, unsalted doubt, and non-meat do not trigger YD 69:13 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates less-half-hour renewed window from full renewed window and salted doubt from unsalted doubt. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the less-half-hour limit as an exception/boundary on the broader renewed-window claim. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exception, and boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_13/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_13/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_13/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_13/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_13/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Soaking within three days and the renewed holding window are faithful.
- [ ] The three-days-less-half-hour boundary is faithful.
- [ ] The salted doubt permission is faithful.
- [ ] Unsalted doubt is not over-permitted.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_13"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
