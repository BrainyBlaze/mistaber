# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_5`
- Branch: `encode/smicha86/u08/yd-70/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_5/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:5` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:5` | `xlog/evidence/smicha86/u08/yd_70/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_5_osrim_after_tzir_release` | `YD 70:5` | A forbidding view prohibits leaving salted meat in salt after the tzir-release point, identified as twelve hours. | forbidding_view_after_tzir_release | no |
| `claim_yd_70_5_reabsorption_reason` | `YD 70:5` | The concern is reabsorption of blood-moisture from the meat surface and salt. | reason_for_forbidding_view | no |
| `claim_yd_70_5_matirim_even_several_days` | `YD 70:5` | A lenient view permits leaving salted meat in salt even for several days. | lenient_view_several_days | no |
| `claim_yd_70_5_lchatchila_follow_osrim` | `YD 70:5` | Initially one should be concerned for the forbidding view. | lchatchila_practical_rule | no |
| `claim_yd_70_5_bedieved_permitted` | `YD 70:5` | Post facto the salted meat is permitted. | bedieved_practical_rule | no |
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
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies forbidding-view, reabsorption-reason, practical lchatchila, bedieved, and lenient-view outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies a before-twelve-hours/before-tzir-release case does not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies twelve hours is the tzir-release boundary and separates lchatchila caution from bedieved permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the source dispute and the bedieved exception boundary are explicit. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority contexts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_5/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_5/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_5/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_5/regression-summary.yaml`
- Regression result: 145 target prior slices, 145 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_5/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The after-tzir-release/twelve-hour forbidding view is faithful.
- [ ] The reabsorption reason is represented at the right level.
- [ ] The several-days lenient view is faithful.
- [ ] The lchatchila concern for the forbidding view is faithful.
- [ ] The bedieved permission is faithful and not over-merged with the lchatchila rule.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`

