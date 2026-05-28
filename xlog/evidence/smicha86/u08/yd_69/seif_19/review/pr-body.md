# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_19`
- Branch: `encode/smicha86/u08/yd-69/seif-19`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_19/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:19`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_19/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_19_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:19` | `xlog/evidence/smicha86/u08/yd_69/seif_19/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:19` | `xlog/evidence/smicha86/u08/yd_69/seif_19/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_19_nonboiling_water_permitted_after_salting_washing` | `YD 69:19` | The first opinion permits placing salted-and-washed meat in non-boiling water. | post_salting_washing_nonboiling_water_permission | no |
| `claim_yd_69_19_some_require_boiling_water` | `YD 69:19` | A stricter opinion requires boiling water for the post-salting placement. | stricter_boiling_water_requirement | no |
| `claim_yd_69_19_rema_custom_first_opinion` | `YD 69:19` | Rema records the custom to follow the first, non-boiling-water-permissive opinion. | rema_custom_follows_first_opinion | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_19.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_19/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_19/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_19.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the first-opinion non-boiling-water permission, stricter boiling-water requirement, and Rema custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies unwashed or unsalted cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies the boiling-water boundary does not overclaim the non-boiling-water permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the first-opinion permission and stricter boiling-water requirement are represented as an authority-boundary conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, and conflict queries are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_19/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_19/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_19/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_19/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_19/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_19/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_19/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The first-opinion non-boiling-water permission is faithful.
- [ ] The stricter boiling-water requirement is faithful.
- [ ] The Rema custom-following-first-opinion claim is faithful.
- [ ] The authority-boundary conflict is acceptable.
- [ ] The negative and boundary cases correctly avoid overextending the source.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_19"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
