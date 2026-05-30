# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_5`
- Branch: `encode/smicha86/u08/yd-70/seif-5-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_5/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/240
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:5` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:5 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:5` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_5_strict_forbids_after_tzir_expelled` | `YD 70:5` | A strict view forbids leaving salted meat in its salt after all tzir has left. | strict_after_tzir_forbidden | no |
| `claim_yd_70_5_twelve_hours_marks_after_tzir` | `YD 70:5` | The source defines the after-all-tzir point as twelve hours. | twelve_hour_boundary | no |
| `claim_yd_70_5_reabsorption_blood_moisture_reason` | `YD 70:5` | The strict reason is reabsorption of blood moisture from the meat surface and salt. | blood_moisture_reabsorption_reason | no |
| `claim_yd_70_5_lenient_permits_even_days` | `YD 70:5` | A lenient view permits leaving salted meat in salt even for several days. | lenient_even_days_permitted | no |
| `claim_yd_70_5_lchatchila_follow_strict` | `YD 70:5` | Lechatchila, one should follow the strict view and not leave the meat in salt after the boundary. | lchatchila_strict_practice | no |
| `claim_yd_70_5_bedieved_permitted` | `YD 70:5` | Bedieved, meat left in salt past the boundary is permitted. | bedieved_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_5.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_5/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_5/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers strict after-tzir prohibition, twelve-hour marker, blood-moisture reabsorption reason, lenient several-days permission, lechatchila strictness, and bedieved permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms salted meat before the twelve-hour/after-tzir boundary does not trigger extended-salt outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates lechatchila strict practice from bedieved permission after the same timing boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-visible strict-versus-lenient and lechatchila-versus-bedieved boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_5/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_5/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_5/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The strict after-all-tzir prohibition is faithful.
- [ ] The twelve-hour boundary is faithful.
- [ ] The blood-moisture reabsorption reason is represented without overclaiming.
- [ ] The lenient several-days permission is faithful.
- [ ] The lechatchila strict practice is distinguished from bedieved permission.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s70_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
