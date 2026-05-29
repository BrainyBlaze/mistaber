# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_1`
- Branch: `encode/smicha86/u07/yd-108/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_1/evidence-manifest.yaml`
## Human Reviewer req
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| src ref | MCP evidence file | Version or language notes | Used for claim ids |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | context for siman 108 |
| `Shulchan Arukh, Yoreh De'ah 108:1` | `xlog/evidence/smicha86/u07/yd_108/seif_1/sources/seif-text.json` | Hebrew src fetched through Sefaria MCP | all `claim_yd_108_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:1` | `xlog/evidence/smicha86/u07/yd_108/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | src ref | Claim summary | Encoding role | Needs escalation |
| `claim_yd_108_1_no_roast_kosher_with_forbidden_same_oven` | `YD 108:1` | Do not roast kosher meat with neveilah or impure meat in one oven even without contact. | same_oven_reicha_precaution | no |
| `claim_yd_108_1_bedieved_roasting_permitted_even_fatty_forbidden` | `YD 108:1` | If roasted together, the permitted meat remains permitted bedieved even when forbidden meat was fatty and permitted meat lean. | bedieved_reicha_leniency | no |
| `claim_yd_108_1_large_open_oven_no_touch_permitted` | `YD 108:1` | A large open oven permits simultaneous roasting when the items do not touch. | large_open_oven_permission | no |
| `claim_yd_108_1_one_covered_item_permitted_even_small_closed` | `YD 108:1` | Covering one item permits roasting even in a small closed oven. | covered_item_permission | no |
| `claim_yd_108_1_rema_meat_milk_same_rule` | `YD 108:1` | Rema applies the same rules to meat and milk. | rema_meat_milk_extension | no |
| `claim_yd_108_1_rema_custom_strict_lechatchila_lenient_bedieved` | `YD 108:1` | Accepted custom is strict lechatchila even in a large oven and lenient bedieved even in a small oven. | rema_custom_lechatchila_bedieved | no |
| `claim_yd_108_1_bread_with_meat_not_with_milk_when_other_bread` | `YD 108:1` | Bread baked with meat should not be eaten with milk when other bread is available. | bread_with_meat_lechatchila_boundary | no |
| `claim_yd_108_1_gentile_bread_with_forbidden_not_bought_when_other_bread` | `YD 108:1` | Gentile bread baked with forbidden food should not be bought when other bread is available. | gentile_bread_purchase_boundary | no |
| `claim_yd_108_1_no_other_bread_treated_bedieved_permitted` | `YD 108:1` | No readily available other bread makes the bread cases bedieved and permitted. | no_other_bread_bedieved_exception | no |
| `claim_yd_108_1_some_require_open_smoke_exit_for_bedieved_reicha_leniency` | `YD 108:1` | Some require an oven smoke exit to rely on bedieved reicha leniency. | stringent_open_smoke_condition | no |
| `claim_yd_108_1_loss_lenient_bedieved_even_fully_closed` | `YD 108:1` | Loss cases are lenient bedieved even when the oven was fully closed. | loss_bedieved_leniency | no |
| `claim_yd_108_1_sharp_food_reicha_forbids_if_both_uncovered` | `YD 108:1` | Sharp food makes reicha significant and forbids bedieved when both are uncovered. | sharp_food_reicha_stringency | no |
| `claim_yd_108_1_sharp_case_one_covered_permitted` | `YD 108:1` | One covered item permits the sharp-food case. | sharp_case_covered_exception | no |
| `claim_yd_108_1_one_pan_uncovered_forbidden_even_bedieved` | `YD 108:1` | Issur and heter under one pan while uncovered are forbidden even bedieved. | one_pan_uncovered_stringency | no |
| `claim_yd_108_1_sequential_roasting_no_concern` | `YD 108:1` | Sequential roasting has no concern by itself. | sequential_no_concern | no |
| `claim_yd_108_1_pan_sweat_forbids_even_sequential_uncovered` | `YD 108:1` | Pan sweat from both uncovered foods forbids even when sequential. | pan_sweat_exception | no |
| `claim_yd_108_1_sixty_in_oven_nullifies_reicha_for_loss` | `YD 108:1` | In loss cases, sixty from permitted oven contents nullifies the reicha concern. | sixty_loss_leniency | no |
| `claim_yd_108_1_chametz_pesach_reicha_forbids_small_closed_uncovered` | `YD 108:1` | Some treat chametz on Pesach as reicha-forbidding even bedieved in a small closed oven with both uncovered. | chametz_pesach_stringency | no |
| `claim_yd_108_1_loss_relies_on_lenient_no_chametz_distinction` | `YD 108:1` | In loss cases one may rely on the view that does not distinguish chametz reicha from other reicha. | chametz_loss_leniency | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_1/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| positive | Source-matching oven, reicha, bread, sharp, pan, sweat, sixty, and chametz/loss cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete condition sets produce no outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates lechatchila/bedieved, open/covered, sharp, sequential, and sweat boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-level exceptions and two source-level conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exceptions, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_1/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] src references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited src.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber same-oven, bedieved, large-open, and covered-item boundaries are faithful.
- [ ] Rema meat/milk, accepted custom, bread, and no-other-bread boundaries are faithful.
- [ ] Open-smoke, loss, sharp-food, one-pan, sequential, pan-sweat, sixty, and chametz/loss boundaries are faithful.
- [ ] Source-level exceptions and conflicts are represented accurately.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u07_s108_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
