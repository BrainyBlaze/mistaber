# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_3`
- Branch: `encode/smicha86/u08/yd-73/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_3/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:3` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:3` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_3_cut_for_roasting_due_to_vessel_blood` | `YD 73:3` | Mechaber requires cutting liver for roasting because of blood in the vessels. | roasting_cut_requirement | no |
| `claim_yd_73_3_cut_after_roasting_if_not_cut_before` | `YD 73:3` | If the liver was not cut before roasting, Mechaber requires cutting it after roasting. | post_roast_cut_remedy | no |
| `claim_yd_73_3_rema_no_cut_needed_for_roasting` | `YD 73:3` | Rema records an opinion that liver does not need cutting for roasting. | rema_no_cut_opinion | no |
| `claim_yd_73_3_rema_custom_no_cut_lchatchila` | `YD 73:3` | Rema records the custom to rely on the no-cut-needed roasting view even initially. | rema_custom_lchatchila | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_3.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_3/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies Mechaber pre-roast cutting, Mechaber post-roast cutting, Rema no-cut view, and Rema lchatchila custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies non-roasting and non-liver cases do not trigger watched liver-roasting outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies after-roasting/no-prior-cut case triggers the post-roast remedy and Rema custom, but not the pre-roast requirement. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies Mechaber cutting requirement versus Rema no-cut view and lchatchila custom, plus exception relations. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_3/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_3/regression-summary.yaml`
- Regression result: 149 target prior slices, 149 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_3/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The Mechaber pre-roast cutting requirement is faithful.
- [ ] The Mechaber post-roast cutting remedy is faithful.
- [ ] The Rema no-cut-needed opinion is faithful.
- [ ] The Rema lchatchila custom is faithful and properly bounded.
- [ ] The conflict and exception relationships are acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
