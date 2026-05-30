# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_3`
- Branch: `encode/smicha86/u08/yd-70/seif-3-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_3/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/238
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:3` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:3 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:3` | `xlog/evidence/smicha86/u08/yd_70/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_3_touching_kosher_treifah_requires_klipah` | `YD 70:3` | Kosher meat salted together with treifah meat requires klipah when the pieces touch. | kosher_treifah_touching_klipah | no |
| `claim_yd_70_3_salted_treifah_unsalted_kosher_requires_klipah` | `YD 70:3` | Salted treifah meat touching unsalted kosher meat requires klipah. | salted_treifah_unsalted_kosher_klipah | no |
| `claim_yd_70_3_tzir_absorption_reason` | `YD 70:3` | The klipah requirement is due to absorbing treifah tzir rather than treifah blood. | tzir_absorption_reason | no |
| `claim_yd_70_3_salted_kosher_unsalted_treifah_washing_only` | `YD 70:3` | Salted kosher meat with unsalted treifah meat is permitted after washing without klipah regardless of above/below placement. | salted_kosher_unsalted_treifah_washing_only | no |
| `claim_yd_70_3_dissent_touching_forbidden_nearby_permitted` | `YD 70:3` | A dissenting view forbids touching pieces and limits permission to nearby pieces whose exudate reaches each other. | dissent_touching_forbidden_nearby_permitted | no |
| `claim_yd_70_3_rema_salted_treifah_unsalted_kosher_forbidden_even_nearby` | `YD 70:3` | Rema forbids salted treifah with unsalted kosher meat even in the nearby exudate-contact case. | rema_salted_treifah_unsalted_kosher_forbidden_even_nearby | no |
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
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers touching kosher/treifah klipah cases, tzir rationale, salted-kosher/unsalted-treifah washing permission, dissent, and Rema nearby-contact boundary. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms out-of-scope missing salting/contact cases do not trigger YD 70:3 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates salting-status reversal, touching versus nearby tzir contact, and Rema's nearby-contact override. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-visible exceptions and conflicts among Mechaber, dissenting view, and Rema boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_3/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_3/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_3/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The kosher/treifah touching klipah requirement is faithful.
- [ ] The treifah-tzir rather than blood rationale is faithful.
- [ ] The salted-kosher/unsalted-treifah washing-only permission is faithful.
- [ ] The dissenting touching versus nearby-contact boundary is faithful.
- [ ] Rema's salted-treifah/unsalted-kosher nearby-contact boundary is faithful.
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
