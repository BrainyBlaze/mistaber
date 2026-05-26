# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_3`
- Branch: `encode/smicha86/u03/yd-92/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:3` | `xlog/evidence/smicha86/u03/yd_92/seif_3/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_3_piece_forbidden_by_milk_whole_piece_forbidden`, `claim_yd_92_3_later_cooked_requires_sixty_whole_piece`, `claim_yd_92_3_recognized_piece_removed_others_permitted`, `claim_yd_92_3_unrecognized_presentable_piece_forbids_all_pieces_sauce_permitted` |
| `Shulchan Arukh, Yoreh De'ah 92:3` | `xlog/evidence/smicha86/u03/yd_92/seif_3/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:3` | `xlog/evidence/smicha86/u03/yd_92/seif_3/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_3_piece_forbidden_by_milk_whole_piece_forbidden` | `YD 92:3` | A piece forbidden by milk makes the whole piece forbidden. | rule | no |
| `claim_yd_92_3_later_cooked_requires_sixty_whole_piece` | `YD 92:3` | Later cooking with other pieces requires sixty against the whole forbidden piece. | rule | no |
| `claim_yd_92_3_recognized_piece_removed_others_permitted` | `YD 92:3` | If the forbidden piece is recognized, it is removed and the other pieces are permitted. | boundary | no |
| `claim_yd_92_3_unrecognized_presentable_piece_forbids_all_pieces_sauce_permitted` | `YD 92:3` | If the forbidden piece is unrecognized and presentable, the sauce is permitted and all pieces are forbidden. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_3.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_3/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Whole-piece prohibition after milk forbids the affected piece. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Later cooking requires sixty and does not create unsupported permission without recognition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Recognition and presentable-piece status determine removal, permission, sauce, and piece outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No source dispute is encoded for this seif; unsupported conflict facts fail the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_3/explain/*.json`
- Regression evidence: 35 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_3"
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
