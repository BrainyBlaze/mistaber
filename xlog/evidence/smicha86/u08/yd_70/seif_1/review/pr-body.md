# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_1`
- Branch: `encode/smicha86/u08/yd-70/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_1/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/236
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:1` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:1 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:1` | `xlog/evidence/smicha86/u08/yd_70/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_1_many_meat_pieces_stacked_permitted` | `YD 70:1` | Mechaber permits salting many meat pieces stacked one on top of another. | many_meat_pieces_stacked_permitted | no |
| `claim_yd_70_1_tzir_emission_prevents_reabsorption` | `YD 70:1` | Ongoing tzir emission prevents the lower piece from absorbing upper blood, even when tzir gathers between pieces. | tzir_emission_prevents_reabsorption | no |
| `claim_yd_70_1_meat_with_meat_scope_includes_poultry` | `YD 70:1` | The stacked-meat permission applies to meat with meat, including ox with kid, lamb, or poultry. | meat_with_meat_scope_includes_poultry | no |
| `claim_yd_70_1_rema_concave_piece_invert_initially` | `YD 70:1` | Rema records an initial custom to invert concave pieces for drainage, while post facto there is no concern. | rema_concave_piece_invert_initially | no |
| `claim_yd_70_1_double_salted_piece_permitted` | `YD 70:1` | Rema permits a twice-salted piece and rejects concern that the second salting drives first-salting blood inward. | double_salted_piece_permitted | no |
| `claim_yd_70_1_meat_with_fish_forbidden_to_salt` | `YD 70:1` | Mechaber forbids salting meat, including poultry, together with fish because fish finish emitting tzir earlier. | meat_with_fish_forbidden_to_salt | no |
| `claim_yd_70_1_poultry_permitted_fish_requires_klipah` | `YD 70:1` | If poultry and fish were salted together, the poultry is permitted while the fish require klipah. | poultry_permitted_fish_requires_klipah | no |
| `claim_yd_70_1_fish_with_scales_permitted` | `YD 70:1` | Fish salted with meat are permitted when their scales remained on during salting. | fish_with_scales_permitted | no |
| `claim_yd_70_1_rema_all_fish_forbidden_without_sixty` | `YD 70:1` | Rema records the custom to forbid all fish without sixty against the poultry when the fish lack scales, while scaled fish remain permitted. | rema_all_fish_forbidden_without_sixty | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_1/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers stacked meat, tzir emission, concave pieces, double salting, fish, scales, and Rema's sixty custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms incomplete or out-of-scope cases do not trigger YD 70:1 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates meat-with-meat from meat-with-fish, after-the-fact fish outcomes, scales, and concave-piece status. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records scales, Rema no-sixty custom, and double-salting as review-visible boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_1/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_1/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The stacked-meat and tzir-emission permissions are faithful.
- [ ] The meat-with-meat scope, including poultry, is faithful.
- [ ] Rema's concave-piece and double-salting clauses are faithful.
- [ ] The meat-with-fish prohibition and after-the-fact poultry/fish outcomes are faithful.
- [ ] The scaled-fish and Rema no-sixty custom boundaries are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
