# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_1`
- Branch: `encode/smicha86/u04/yd-96/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 96` | `xlog/evidence/smicha86/u04/yd_96/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_96_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 96:1` | `xlog/evidence/smicha86/u04/yd_96/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 96:1` | `xlog/evidence/smicha86/u04/yd_96/seif_1/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_96_1_sharp_cut_with_ben_yomo_or_unclean_meat_knife_forbidden_with_dairy_until_remedy` | `YD 96:1` | Sharp radish or beet cut with a same-day meat knife or an uncleaned meat knife may not be eaten with dairy until a finger-width cut-place portion is removed. | sharp_food_meat_knife_dairy_restriction | no |
| `claim_yd_96_1_no_meat_taste_after_tasting_permits_with_rinsing` | `YD 96:1` | If tasting establishes that there is no meat taste, the sharp food is permitted with dairy after rinsing. | no_meat_taste_rinsing_permission | no |
| `claim_yd_96_1_some_extend_to_clean_non_ben_yomo_meat_knife` | `YD 96:1` | Some authorities extend the same sharp-food restriction to a clean meat knife that is not ben-yomo. | yesh_omrim_clean_non_ben_yomo_extension | no |
| `claim_yd_96_1_cooked_without_netilah_or_tasting_requires_sixty_against_knife_contact` | `YD 96:1` | Cooking with milk without netilah or tasting requires sixty against the part touched by the knife. | cooked_in_milk_sixty_against_contact | no |
| `claim_yd_96_1_gentile_knife_same_rule` | `YD 96:1` | Cutting with a gentile's knife follows the same rule. | gentile_knife_same_rule | no |
| `claim_yd_96_1_rema_fine_cut_requires_sixty_against_whole_radish` | `YD 96:1` | If the radish was cut very finely, Rema requires sixty against the whole radish. | rema_fine_cut_whole_radish_sixty | no |
| `claim_yd_96_1_rema_lchatchila_whole_radish_forbidden_with_dairy` | `YD 96:1` | Rema records the initial practice to forbid the whole radish with dairy when cut with a meat knife. | rema_lchatchila_whole_radish_stringency | no |
| `claim_yd_96_1_rema_bedieved_only_netilah_forbidden` | `YD 96:1` | After the fact, Rema does not forbid more than the netilah amount. | rema_bedieved_netilah_boundary | no |
| `claim_yd_96_1_rema_radish_greens_no_concern` | `YD 96:1` | Cutting only the radish greens is not a concern. | rema_radish_greens_exclusion | no |
| `claim_yd_96_1_rema_doubtful_prohibited_knife_lenient` | `YD 96:1` | Doubt about a prohibited knife is treated leniently; tail cuts are assumed to be tool cuts. | rema_doubtful_prohibited_knife_leniency | no |
| `claim_yd_96_1_rema_only_knife_cut_available_permit_by_netilah` | `YD 96:1` | Where only knife-cut radishes are available, the practice is to buy them and permit by netilah. | rema_market_netilah_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_1.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ben-yomo meat-knife cut radish is forbidden with dairy until remedy. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Radish greens cut with a meat knife have no concern. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | No meat taste after tasting permits with rinsing. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber baseline and Rema lchatchila stringency are both visible. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_1/explain/*.json`
- Regression evidence: 59 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_96/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s96_seif_1"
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
