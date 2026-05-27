# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s100_seif_4`
- Branch: `encode/smicha86/u05/yd-100/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_100/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 100:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 100` | `xlog/evidence/smicha86/u05/yd_100/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_100_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 100:4` | `xlog/evidence/smicha86/u05/yd_100/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 100:4` | `xlog/evidence/smicha86/u05/yd_100/seif_4/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_100_4_three_worms_forbid_cooked_vegetables` | `YD 100:4` | Three worms found in cooked vegetables forbid the vegetables. | cooked_vegetable_outcome | no |
| `claim_yd_100_4_filtered_cooking_liquid_permitted` | `YD 100:4` | The cooked-vegetable liquid is permitted after filtering. | filtered_liquid_outcome | no |
| `claim_yd_100_4_washed_checked_meat_permitted` | `YD 100:4` | Meat in the same cooked context is permitted after washing and checking. | washed_checked_meat_outcome | no |
| `claim_yd_100_4_scope_requires_cooked_vegetables_three_worms` | `YD 100:4` | The seif is scoped to cooked vegetables where three worms were found. | application_conditions | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_4.xlog`
- `xlog/scenarios/smicha86/u05/yd_100/seif_4/*.xlog`
- `xlog/evidence/smicha86/u05/yd_100/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Three worms in cooked vegetables produce differentiated vegetable, liquid, and meat outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing the three-worm trigger, filtering, or checking facts produce no YD 100:4 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | With three worms but unfiltered liquid and unchecked meat, only the cooked vegetables are forbidden. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The seif does not collapse the whole cooked context into all contents forbidden. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_100/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_100/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_100/seif_4/explain/*.json`
- Regression evidence: 86 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_100/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_100/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s100_seif_4"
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
