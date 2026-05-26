# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_2`
- Branch: `encode/smicha86/u04/yd-96/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 96` | `xlog/evidence/smicha86/u04/yd_96/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_96_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 96:2` | `xlog/evidence/smicha86/u04/yd_96/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 96:2` | `xlog/evidence/smicha86/u04/yd_96/seif_2/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_96_2_garlic_onion_leek_horseradish_follow_radish_cut_rule` | `YD 96:2` | Garlic, onions, leeks, and horseradish cut with the relevant knife follow the radish knife-cut rule. | named_sharp_foods_follow_radish_rule | no |
| `claim_yd_96_2_similar_sharp_items_follow_radish_cut_rule` | `YD 96:2` | Similar sharp foods cut with the relevant knife follow the radish knife-cut rule. | similar_sharp_foods_follow_radish_rule | no |
| `claim_yd_96_2_sour_fruits_follow_radish_cut_rule` | `YD 96:2` | Sour fruits cut with the relevant knife follow the radish knife-cut rule. | sour_fruits_follow_radish_rule | no |
| `claim_yd_96_2_salted_fish_follow_radish_cut_rule` | `YD 96:2` | Salted fish cut with the relevant knife follow the radish knife-cut rule. | salted_fish_follow_radish_rule | no |
| `claim_yd_96_2_rema_gentile_sharp_preserves_permitted_special_utensils` | `YD 96:2` | Rema permits gentile sharp preserves such as ginger when prepared with designated utensils. | rema_gentile_sharp_preserve_special_utensil_permission | no |
| `claim_yd_96_2_rema_gentile_sharp_preserves_permitted_plucked_without_knife` | `YD 96:2` | Rema permits gentile sharp preserves when the item is plucked or detached rather than cut by a problematic knife. | rema_gentile_sharp_preserve_plucked_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_2.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Garlic cut with a meat knife follows the radish knife-cut rule. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Gentile ginger preserve with special utensils is permitted. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Sour fruit, salted fish, and plucked gentile ginger preserve edge cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema special-utensil permission is an exception to the similar-sharp-food concern. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_2/explain/*.json`
- Regression evidence: 60 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_96/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s96_seif_2"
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
