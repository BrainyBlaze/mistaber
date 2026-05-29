# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_2`
- Branch: `encode/smicha86/u08/yd-73/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_2/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:2` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:2` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_2_strict_law_scalded_liver_cookable` | `YD 73:2` | Scalding in vinegar or boiling water, puncturing, and removing blood vessels permits later cooking according to strict law. | strict_law_scalding_preparation | no |
| `claim_yd_73_2_geonim_forbid_lchatchila_scalding_method` | `YD 73:2` | The Geonim forbid relying on that scalding method initially. | geonim_lchatchila_restriction | no |
| `claim_yd_73_2_bedieved_scalded_liver_permitted` | `YD 73:2` | If the scalding method was already used, the liver is permitted bedieved. | bedieved_scalding_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies strict-law permission, Geonim lchatchila restriction, and bedieved permission for complete scalding preparation. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies scalding without removing blood vessels does not trigger watched outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies complete lchatchila preparation produces strict-law permission and Geonim restriction but not the bedieved permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies strict-law permission versus Geonim lchatchila restriction and the bedieved exception relation. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, and supports are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_2/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_2/regression-summary.yaml`
- Regression result: 148 target prior slices, 148 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The strict-law scalding, puncturing, and blood-vessel-removal permission is faithful.
- [ ] The Geonim lchatchila restriction is faithful.
- [ ] The bedieved permission is faithful and properly bounded.
- [ ] The conflict and exception relationships are acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
