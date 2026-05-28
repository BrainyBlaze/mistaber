# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_21`
- Branch: `encode/smicha86/u08/yd-69/seif-21`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_21/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:21`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_21_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:21` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:21` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_21_salt_unavailable_roast_to_expel_blood` | `YD 69:21` | Mechaber requires roasting meat to expel blood when salt is unavailable. | salt_unavailable_roasting_requirement | no |
| `claim_yd_69_21_cook_after_blood_expelled_by_roasting` | `YD 69:21` | Mechaber permits cooking after blood has been expelled by roasting. | post_roast_cooking_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_21.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_21/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_21/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | authority-boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_21.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the salt-unavailable roasting requirement and cooking permission after blood is expelled by roasting. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies salt-available, partial-roast, and missing cooking-context cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies the before-roasting and after-blood-expelled states remain distinct. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies no authority conflict or exception is introduced for this dispute-free seif. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, and conditions are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_21/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_21/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_21/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_21/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_21/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_21/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_21/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The salt-unavailable roasting requirement is faithful.
- [ ] The cooking permission after blood is expelled by roasting is faithful.
- [ ] The absence of authority conflict or exception is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_21"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
