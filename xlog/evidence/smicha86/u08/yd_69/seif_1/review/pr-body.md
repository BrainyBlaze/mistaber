# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_1`
- Branch: `encode/smicha86/u08/yd-69/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:1` | `xlog/evidence/smicha86/u08/yd_69/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:1` | `xlog/evidence/smicha86/u08/yd_69/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_1_meat_requires_washing_before_salting` | `YD 69:1` | Meat requires washing before the salting process. | pre_salting_washing_requirement | no |
| `claim_yd_69_1_butcher_washing_removes_home_washing` | `YD 69:1` | Prior butcher washing satisfies the pre-salting washing requirement at home. | prior_washing_sufficiency | no |
| `claim_yd_69_1_cut_after_washing_requires_rewashing` | `YD 69:1` | Cutting meat after washing requires a new washing before salting. | post_wash_cut_rewash_requirement | no |
| `claim_yd_69_1_hooves_removed_after_washing_requires_rewashing` | `YD 69:1` | Removing hooves after washing requires re-washing. | post_wash_hoof_removal_rewash_requirement | no |
| `claim_yd_69_1_no_rewashing_counts_unwashed` | `YD 69:1` | Missing required re-washing after a new cut or hoof removal leaves the meat treated as unwashed. | missed_rewash_unwashed_status | no |
| `claim_yd_69_1_ideal_half_hour_soaking` | `YD 69:1` | The preferred washing method is about a half-hour soak followed by washing in that water. | ideal_pre_salting_soak_method | no |
| `claim_yd_69_1_thorough_rinsing_without_soaking_sufficient` | `YD 69:1` | Thorough rinsing without soaking is sufficient after the fact. | rinse_only_sufficiency | no |
| `claim_yd_69_1_drain_before_salting_protects_salt_action` | `YD 69:1` | After washing, meat should drain briefly before salting so the salt can draw blood. | drain_before_salting | no |
| `claim_yd_69_1_soaking_vessel_not_used_other_purposes` | `YD 69:1` | The meat-soaking vessel is not used for other purposes. | soaking_vessel_custom | no |
| `claim_yd_69_1_twenty_four_hour_soak_forbids_meat_and_vessel` | `YD 69:1` | Twenty-four-hour meat soaking forbids both meat and vessel. | twenty_four_hour_soak_prohibition | no |
| `claim_yd_69_1_less_than_twenty_four_hour_soak_no_concern` | `YD 69:1` | Less-than-twenty-four-hour soaking does not trigger the prohibition. | short_soak_no_concern | no |
| `claim_yd_69_1_forbidden_soaking_vessel_reusable_for_meat_soaking` | `YD 69:1` | A forbidden soaking vessel may still be used again for meat soaking. | forbidden_vessel_reuse_for_soaking | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Pre-salting washing, butcher washing, post-wash cutting, missed re-washing, ideal soaking, rinse-only sufficiency, and draining before salting. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Already-washed meat with no new cut, cut-before-washing, incomplete rinse, and unknown soak duration do not trigger this slice's outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Hoof-removal rewash, soaking-vessel use, twenty-four-hour soak, less-than-twenty-four-hour soak, and forbidden-vessel reuse boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures the ideal-vs-sufficient washing boundary and vessel other-use custom versus meat-soaking reuse boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exceptions, conflicts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_1/explain/*.json`
- Regression evidence: 120 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The pre-salting washing requirement is faithful.
- [ ] The butcher-washing exception is faithful.
- [ ] The post-wash cut and hoof-removal re-washing requirements are faithful.
- [ ] The missed re-washing status as unwashed is faithful.
- [ ] The ideal half-hour soaking method and rinse-only sufficiency boundary are faithful.
- [ ] The drain-before-salting rule is faithful.
- [ ] The twenty-four-hour soak prohibition and less-than-twenty-four-hour boundary are faithful.
- [ ] The soaking-vessel custom and forbidden-vessel reuse boundary are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`
