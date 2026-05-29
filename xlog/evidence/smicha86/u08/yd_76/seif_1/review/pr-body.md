# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_1`
- Branch: `encode/smicha86/u08/yd-76/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_1/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:1` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:1` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_1_roast_meat_needs_no_salting` | `YD 76:1` | Mechaber rules that meat being roasted does not require salting before roasting. | roast_meat_no_salting_requirement | no |
| `claim_yd_76_1_fire_draws_own_blood` | `YD 76:1` | The reason roasting does not require salting is that fire draws out the blood intrinsic to that piece. | fire_draws_intrinsic_blood | no |
| `claim_yd_76_1_external_blood_not_drawn_by_fire` | `YD 76:1` | Blood from another source that drips onto the roast is not treated as drawn out by fire, even when cold. | external_blood_fire_boundary | no |
| `claim_yd_76_1_external_blood_forbids_netilah` | `YD 76:1` | External blood that drips onto the roast forbids the roast to the depth of kedei netilah rather than being ignored. | external_blood_netilah_requirement | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies no-salting for roasted meat, fire drawing intrinsic blood, external cold blood not being drawn by fire, and netilah for external blood on roast. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies raw unsalted meat, underspecified roast, and external blood without roast contact do not trigger watched seif 1 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies hot external blood also requires netilah, cold external blood remains outside fire-drawing, and no fire-draws-external-blood outcome exists. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts between intrinsic blood, external blood, no-salting, and netilah. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_1/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_76/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_76/seif_1/regression-summary.yaml`
- Regression result: 153 target prior slices, 153 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The no-salting rule for roasted meat is faithful.
- [ ] The fire-draws-intrinsic-blood rationale is faithful.
- [ ] The external-blood boundary is faithful, including cold external blood.
- [ ] The netilah requirement for external blood on roast is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
