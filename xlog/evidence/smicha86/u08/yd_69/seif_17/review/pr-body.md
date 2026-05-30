# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_17`
- Branch: `encode/smicha86/u08/yd-69/seif-17-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_17/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/231
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:17`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:17` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:17 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:17` | `xlog/evidence/smicha86/u08/yd_69/seif_17/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_17_perforated_vessel_hot_food_permitted` | `YD 69:17` | Mechaber permits hot food use in a perforated salting vessel. | perforated_vessel_hot_food_permitted | no |
| `claim_yd_69_17_some_forbid_hot_food` | `YD 69:17` | Mechaber records a stricter view forbidding hot food use in the perforated salting vessel. | some_forbid_hot_food_in_perforated_vessel | no |
| `claim_yd_69_17_rema_lechatchila_avoid_hot_food` | `YD 69:17` | Rema says to avoid hot food use in the perforated salting vessel lechatchila. | lechatchila_avoid_hot_food | no |
| `claim_yd_69_17_rema_bedieved_hot_food_permitted` | `YD 69:17` | Rema permits the hot food use post facto. | bedieved_hot_food_permitted | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_17.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_17/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_17/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_17.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers Mechaber's permissive hot-food rule, the stricter view, and Rema's lechatchila and bedieved outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms non-perforated, cold, ordinary-vessel, and no-hot-use cases do not trigger YD 69:17 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates perforated from non-perforated hot-food use and lechatchila caution from bedieved permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the permissive/strict dispute and lechatchila/bedieved split as review-visible boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_17/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_17/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_17/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_17/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_17/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber's perforated-vessel hot-food permission is faithful.
- [ ] The stricter view forbidding hot food is represented faithfully.
- [ ] Rema's lechatchila caution is faithful.
- [ ] Rema's bedieved permission is faithful.
- [ ] The lechatchila/bedieved and permissive/strict boundaries are acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_17"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
