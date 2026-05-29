# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_6`
- Branch: `encode/smicha86/u08/yd-73/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_6/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:6` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:6` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_6_roasted_poultry_liver_permitted` | `YD 73:6` | Mechaber permits poultry when liver is found inside it after roasting. | roasted_poultry_liver_permission | no |
| `claim_yd_73_6_rema_roasted_poultry_peel_stringency` | `YD 73:6` | Rema records a non-required stringency to remove a thin layer around a liver found in roasted poultry. | rema_roasted_liver_peel_stringency | no |
| `claim_yd_73_6_cooked_poultry_requires_sixty_against_liver` | `YD 73:6` | Cooked poultry with liver requires sixty-to-one nullification against the liver. | cooked_poultry_liver_sixty_requirement | no |
| `claim_yd_73_6_rema_whole_attached_liver_makes_poultry_neveilah` | `YD 73:6` | Rema applies chaticha na'asis neveilah when a whole liver is attached to cooked poultry, requiring sixty against the entire poultry from other pot contents. | attached_whole_liver_chann_requirement | no |
| `claim_yd_73_6_rema_attached_liver_piece_makes_piece_neveilah` | `YD 73:6` | Rema extends the attached-liver rule to a liver piece attached to a poultry piece when that piece lacks sixty against the liver. | attached_liver_piece_chann_requirement | no |
| `claim_yd_73_6_rema_unattached_liver_pot_combines_sixty` | `YD 73:6` | When the liver is not attached, the whole pot joins to make sixty against the liver, permitting the pot contents when sixty is present. | unattached_liver_pot_sixty_permission | no |
| `claim_yd_73_6_rema_liver_itself_forbidden` | `YD 73:6` | Even when the cooked pot contents are permitted through sixty, the liver itself remains forbidden. | cooked_liver_itself_forbidden | no |
| `claim_yd_73_6_rema_egg_stuffed_poultry_cooked_boundary` | `YD 73:6` | Egg-stuffed poultry containing a liver or heart is treated as cooked, requiring sixty from the poultry itself excluding stuffing; lacking that, everything is forbidden. | egg_stuffing_cooked_boundary | no |
| `claim_yd_73_6_rema_meat_stuffed_without_eggs_roasted_boundary` | `YD 73:6` | Meat-stuffed poultry without congealed eggs blocking blood flow is treated as roasted rather than cooked. | meat_stuffing_roasted_boundary | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_6.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_6/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies roasted-poultry permission, peel stringency, cooked sixty requirement, attached liver CHaN rules, unattached liver pot-combination permission, liver-itself prohibition, and stuffing boundaries. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies unrelated poultry, cooked cases without liver, and insufficiently specified stuffing do not trigger watched seif 6 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies unattached liver with sixty, egg-stuffed cooked classification, and meat-stuffed roasted classification boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts among attached-liver CHaN, unattached-liver nullification, liver-itself prohibition, and stuffing classifications. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_6/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_6/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_6/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_6/regression-summary.yaml`
- Regression result: 152 target prior slices, 152 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_6/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The roasted-poultry liver permission is faithful.
- [ ] The roasted-poultry peel stringency is faithful as a stringency.
- [ ] The cooked-poultry sixty requirement is faithful.
- [ ] The attached whole-liver CHaN rule is faithful.
- [ ] The attached liver-piece CHaN rule is faithful.
- [ ] The unattached-liver pot-combination permission is faithful.
- [ ] The liver-itself prohibition after sixty is faithful.
- [ ] The egg-stuffed cooked boundary is faithful.
- [ ] The meat-stuffed roasted boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
