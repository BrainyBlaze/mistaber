# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_6`
- Branch: `encode/smicha86/u03/yd-92/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:6` | `xlog/evidence/smicha86/u03/yd_92/seif_6/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_6_custom_forbids_above_sauce_non_fire_side`, `claim_yd_92_6_small_drop_fire_side_permits_food_and_pot`, `claim_yd_92_6_large_amount_requires_opposite_sauce_and_sixty`, `claim_yd_92_6_rema_pot_forbidden_and_immediate_pour`, `claim_yd_92_6_rema_second_cooking_same_law` |
| `Shulchan Arukh, Yoreh De'ah 92:6` | `xlog/evidence/smicha86/u03/yd_92/seif_6/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:6` | `xlog/evidence/smicha86/u03/yd_92/seif_6/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_6_custom_forbids_above_sauce_non_fire_side` | `YD 92:6` | Custom forbids a small drop on the pot wall above the sauce level on the side away from the fire. | custom_rule | no |
| `claim_yd_92_6_small_drop_fire_side_permits_food_and_pot` | `YD 92:6` | A small drop on the fire side is burned and dried by the fire, permitting the case and the pot. | exception | no |
| `claim_yd_92_6_large_amount_requires_opposite_sauce_and_sixty` | `YD 92:6` | A large milk amount is not permitted even on the fire side unless it is opposite the sauce and there is sixty. | boundary | no |
| `claim_yd_92_6_rema_pot_forbidden_and_immediate_pour` | `YD 92:6` | Rema says the pot is forbidden even when the food has sixty, and the food should be poured immediately from the other side. | gloss | no |
| `claim_yd_92_6_rema_second_cooking_same_law` | `YD 92:6` | Rema says later cooking in that pot follows the same law as the first time. | recurrence | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_6.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_6/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_6/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Custom forbids the small non-fire-side, above-sauce wall drop. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Fire-side small drop permits the case and the pot, and rejects the non-fire-side forbidden outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Large-amount sauce/sixty boundary, Rema pot status, immediate pouring, and later cooking. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_6/explain/*.json`
- Regression evidence: 38 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_6"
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
