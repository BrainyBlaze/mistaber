# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_5`
- Branch: `encode/smicha86/u08/yd-73/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_5/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:5` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:5` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_5_mechaber_salt_liver_below_not_above` | `YD 73:5` | Mechaber requires liver not be salted above meat initially; if salted with meat, it should be below. | liver_salting_position_lchatchila | no |
| `claim_yd_73_5_rema_custom_not_salt_liver` | `YD 73:5` | Rema records the custom not to salt liver at all, even alone, and not to deviate from that custom. | rema_custom_no_liver_salting | no |
| `claim_yd_73_5_rema_light_salt_for_roasting` | `YD 73:5` | Rema allows only light salting when liver is on a spit or fire for roasting. | rema_light_salting_roasting_boundary | no |
| `claim_yd_73_5_rema_salted_liver_bedieved_permitted` | `YD 73:5` | Rema permits the result after the fact when liver was salted alone or with meat, even above meat. | rema_salted_liver_bedieved_permission | no |
| `claim_yd_73_5_rema_poultry_peel_stringency` | `YD 73:5` | Rema records a non-required stringency to peel or cut slightly around liver attached to poultry. | poultry_attached_liver_stringency | no |
| `claim_yd_73_5_rema_wash_after_roasting` | `YD 73:5` | Rema records a custom to wash liver after roasting while permitting it after the fact if not washed. | post_roast_washing_custom_and_bedieved_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_5.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_5/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_5/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies Mechaber salting placement, Rema no-salting custom, light-salting boundary, bedieved permission, poultry stringency, washing custom, and non-washing permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies meat without liver and unroasted liver do not trigger watched liver salting or washing outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies salted liver alone is permitted and unwashed roasted liver is permitted without producing the wash-custom outcome. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts among Mechaber placement, Rema no-salting custom, light salting, and bedieved permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_5/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_5/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_5/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_5/regression-summary.yaml`
- Regression result: 151 target prior slices, 151 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_5/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The Mechaber liver-salting placement rule is faithful.
- [ ] The Rema no-salting custom is faithful and properly scoped.
- [ ] The light-salting roasting boundary is faithful.
- [ ] The bedieved permission for salted liver is faithful.
- [ ] The poultry-attached liver stringency is faithful as a stringency.
- [ ] The after-roasting washing custom and non-washing permission are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
