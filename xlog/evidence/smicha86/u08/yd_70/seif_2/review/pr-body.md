# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_2`
- Branch: `encode/smicha86/u08/yd-70/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_2/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:2` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:2` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_2_prior_scope_both_salted` | `YD 70:2` | Mechaber limits the prior fish-poultry salting concern to a case where both fish and poultry were salted together. | prior_fish_poultry_scope_both_salted | no |
| `claim_yd_70_2_prior_scope_poultry_salted_fish_unsalted` | `YD 70:2` | Mechaber includes salted poultry with unsalted fish in the prior fish-poultry salting concern. | prior_fish_poultry_scope_poultry_salted | no |
| `claim_yd_70_2_fish_salted_poultry_unsalted_permitted` | `YD 70:2` | Mechaber permits fish without klipah when the fish is salted and the poultry is unsalted. | fish_salted_poultry_unsalted_permission | no |
| `claim_yd_70_2_rema_fish_above_poultry_permitted` | `YD 70:2` | Rema permits fish above poultry even when both were salted. | fish_above_poultry_permission | no |
| `claim_yd_70_2_rema_after_poultry_salting_time_permitted` | `YD 70:2` | Rema permits fish placed near poultry after the poultry completed the required salting time. | after_required_salting_time_permission | no |
| `claim_yd_70_2_rema_fish_in_meat_salted_vessel_permitted` | `YD 70:2` | Rema permits fish salted in a meat-salting vessel. | salting_vessel_permission | no |
| `claim_yd_70_2_rema_washed_fish_already_expelled_forbidden_scope` | `YD 70:2` | Rema scopes the forbidden fish case to fish that already expelled blood and were washed. | washed_fish_forbidden_scope | no |
| `claim_yd_70_2_rema_never_salted_fish_permitted` | `YD 70:2` | Rema permits never-salted fish that has not yet expelled its own blood when placed with salted poultry. | never_salted_fish_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the scoped prior concern, fish-salted/poultry-unsalted permission, fish-above-poultry permission, completed-salting-time permission, vessel permission, and never-salted-fish permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies incomplete salting, placement, vessel, elapsed-time, and fish-status facts do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies above/below placement, after/before salting-time, washed/never-salted fish, and meat-salting vessel boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies this slice records exception/scoping boundaries but no authority conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, and exceptions are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_2/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The both-salted and poultry-salted/fish-unsalted prior-concern scope is faithful.
- [ ] The fish-salted/poultry-unsalted permission without klipah is faithful.
- [ ] The fish-above-poultry Rema permission is faithful.
- [ ] The after-required-salting-time Rema permission is faithful.
- [ ] The meat-salting-vessel permission is faithful.
- [ ] The already-expelled-and-washed fish forbidden scope is faithful.
- [ ] The never-salted fish permission is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
