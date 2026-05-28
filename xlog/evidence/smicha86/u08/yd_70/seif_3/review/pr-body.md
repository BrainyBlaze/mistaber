# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_3`
- Branch: `encode/smicha86/u08/yd-70/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_3/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:3` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:3` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_3_both_salted_touching_requires_klipah` | `YD 70:3` | Mechaber requires klipah removal when kosher meat and treifah meat are salted together and touch. | both_salted_touching_klipah_rule | no |
| `claim_yd_70_3_issur_salted_heter_bland_touching_requires_klipah` | `YD 70:3` | Mechaber requires klipah removal when salted treifah meat touches bland kosher meat. | issur_salted_heter_bland_touching_klipah_rule | no |
| `claim_yd_70_3_tzir_absorption_reason` | `YD 70:3` | The klipah requirement is based on treifah tzir absorption rather than treifah blood absorption. | tzir_absorption_reason | no |
| `claim_yd_70_3_heter_salted_issur_bland_washing_without_klipah` | `YD 70:3` | Mechaber permits heter-salted, issur-bland contact with washing only. | heter_salted_issur_bland_washing_exception | no |
| `claim_yd_70_3_heter_salted_position_irrelevant` | `YD 70:3` | Mechaber makes the heter-salted, issur-bland permission independent of upper/lower placement. | heter_salted_position_boundary | no |
| `claim_yd_70_3_touching_dissent_forbids_direct_contact` | `YD 70:3` | A dissenting view forbids direct touching in the heter-salted, issur-bland case. | direct_touching_dissent | no |
| `claim_yd_70_3_dissent_adjacent_exudate_only_permits` | `YD 70:3` | The dissenting view limits permission to adjacent, non-touching pieces whose exudates meet. | adjacent_exudate_only_boundary | no |
| `claim_yd_70_3_rema_issur_salted_heter_bland_even_adjacent_forbidden` | `YD 70:3` | Rema forbids salted-issur, bland-heter cases even when the pieces are only adjacent enough for exudates to touch. | rema_issur_salted_adjacent_stringency | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_3.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_3/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies klipah, washing-only, dissent, and Rema adjacent-exudate outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies incomplete salting/contact facts and unrelated bland-contact cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies upper/lower placement, direct contact, adjacent exudate contact, and Rema's adjacent-exudate stringency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the Mechaber washing-only result and dissenting direct-touching stringency are both represented and linked by conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, exceptions, and conflict are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_3/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_3/regression-summary.yaml`
- Regression result: 143 target prior slices, 143 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_3/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The klipah requirement for both-salted touching is faithful.
- [ ] The klipah requirement for salted treifah with bland kosher meat is faithful.
- [ ] The tzir-not-blood rationale is faithful.
- [ ] The heter-salted, issur-bland washing-only result is faithful.
- [ ] The upper/lower placement boundary is faithful.
- [ ] The dissenting direct-touching stringency is faithful.
- [ ] The adjacent-exudate-only dissent boundary is faithful.
- [ ] Rema's salted-issur adjacent-exudate stringency is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
