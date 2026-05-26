# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_3`
- Branch: `encode/smicha86/u04/yd-97/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97` | `xlog/evidence/smicha86/u04/yd_97/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_97_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 97:3` | `xlog/evidence/smicha86/u04/yd_97/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 97:3` | `xlog/evidence/smicha86/u04/yd_97/seif_3/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_97_3_bread_baked_with_roast_forbidden_with_milk_small_oven` | `YD 97:3` | Bread baked together with roast meat in a small oven is forbidden with milk. | bread_baked_with_roast_forbidden_with_milk_small_oven | no |
| `claim_yd_97_3_fish_roasted_with_meat_forbidden_with_milk_small_oven` | `YD 97:3` | Fish roasted together with meat in a small oven is forbidden with milk. | fish_roasted_with_meat_forbidden_with_milk_small_oven | no |
| `claim_yd_97_3_large_open_oven_permits_with_milk` | `YD 97:3` | A large open oven permits the bread or fish to be eaten with milk. | large_open_oven_exception | no |
| `claim_yd_97_3_covered_roast_permits_even_narrow_oven` | `YD 97:3` | Covered roast permits co-baked food with milk even in a narrow oven. | covered_roast_exception | no |
| `claim_yd_97_3_covered_pastida_opening_permits_even_narrow_oven` | `YD 97:3` | A covered pastida opening permits co-baked bread with milk even in a narrow oven. | covered_pastida_opening_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_3.xlog`
- `xlog/scenarios/smicha86/u04/yd_97/seif_3/*.xlog`
- `xlog/evidence/smicha86/u04/yd_97/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Bread baked with roast meat and fish roasted with meat in a small oven are forbidden with milk. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Plain bread not baked with meat is outside this seif's restriction. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Large open oven, covered roast, and covered pastida opening permit. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The source-level exceptions are visible beside the small-oven prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_3/explain/*.json`
- Regression evidence: 66 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_97/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s97_seif_3"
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
