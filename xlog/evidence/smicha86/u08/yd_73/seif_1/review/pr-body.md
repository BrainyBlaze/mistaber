# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_1`
- Branch: `encode/smicha86/u08/yd-73/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_1/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:1` | `xlog/evidence/smicha86/u08/yd_73/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:1` | `xlog/evidence/smicha86/u08/yd_73/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_1_liver_abundant_blood` | `YD 73:1` | Liver contains abundant blood. | liver_blood_premise | no |
| `claim_yd_73_1_no_lchatchila_cook_by_salting` | `YD 73:1` | Salting alone is not a lchatchila route for cooking liver in a pot. | lchatchila_salting_limit | no |
| `claim_yd_73_1_cross_cut_down_roast_then_cook` | `YD 73:1` | Cross-cut, place cut side down, roast until fit to eat, then cook. | liver_roast_remedy | no |
| `claim_yd_73_1_rema_punctures_equivalent` | `YD 73:1` | Rema treats many knife punctures as equivalent to cross-cutting. | rema_preparation_equivalence | no |
| `claim_yd_73_1_rema_gall_removal_allows_flow` | `YD 73:1` | Removing the gall with adjacent liver suffices because blood can flow from there. | rema_blood_flow_path | no |
| `claim_yd_73_1_rema_remove_vessels_after_roast` | `YD 73:1` | If prior preparation was not done, remove vessels after roasting and then cook. | rema_post_roast_remediation | no |
| `claim_yd_73_1_rema_cut_liver_needs_no_extra_prep` | `YD 73:1` | Already-cut liver needs no extra preparation; the stated preparations apply to whole liver. | rema_whole_cut_boundary | no |
| `claim_yd_73_1_rema_wash_after_roast_before_cook` | `YD 73:1` | Wash liver after roasting before cooking. | rema_post_roast_washing | no |
| `claim_yd_73_1_rema_unwashed_post_roast_permitted_bedieved` | `YD 73:1` | If the post-roast washing was omitted and it was cooked, it is permitted bedieved. | rema_bedieved_no_wash | no |
| `claim_yd_73_1_bedieved_unroasted_cooked_alone_liver_permitted` | `YD 73:1` | Bedieved, liver cooked alone without prior roasting is permitted. | bedieved_liver_permission | no |
| `claim_yd_73_1_unroasted_cooked_alone_pot_forbidden` | `YD 73:1` | The pot is forbidden after liver was cooked alone without roasting. | pot_status_after_unroasted_liver | no |
| `claim_yd_73_1_yesh_mi_forbids_liver` | `YD 73:1` | A dissenting authority forbids the liver in the unroasted cooked-alone case. | dissenting_liver_forbiddance | no |
| `claim_yd_73_1_rema_custom_forbids_all_even_salted` | `YD 73:1` | Rema records the custom to forbid everything even if the liver was salted before cooking. | rema_custom_forbids_all | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies liver blood premise, salting-alone limit, roast remedy, Rema preparation alternatives, washing rules, bedieved unwashed permission, cooked-alone liver/pot outcomes, dissent, and custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies missing lchatchila, missing cut-side-down, missing bedieved, and missing liver-cooked-alone pot conditions do not produce watched outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies whole versus already-cut liver and post-roast wash versus bedieved no-wash boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies salting-alone versus roast remedy, bedieved permission versus dissent, and Rema custom versus bedieved permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority contexts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_1/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_1/regression-summary.yaml`
- Regression result: 147 target prior slices, 147 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The liver blood premise and salting-alone lchatchila limit are faithful.
- [ ] The cross-cut, cut-side-down, roast-until-fit, then cook remedy is faithful.
- [ ] Rema's puncture and gall-removal alternatives are faithful.
- [ ] The whole-liver versus already-cut-liver boundary is faithful.
- [ ] The post-roast washing and omitted-washing bedieved rule is faithful.
- [ ] The cooked-alone-without-roasting liver, pot, dissenting authority, and Rema custom outcomes are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
