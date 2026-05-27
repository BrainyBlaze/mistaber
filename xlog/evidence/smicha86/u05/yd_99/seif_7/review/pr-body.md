# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s99_seif_7`
- Branch: `encode/smicha86/u05/yd-99/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_99/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 99:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 99` | `xlog/evidence/smicha86/u05/yd_99/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_99_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 99:7` | `xlog/evidence/smicha86/u05/yd_99/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 99:7` | `xlog/evidence/smicha86/u05/yd_99/seif_7/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_99_7_abundant_use_vessel_permitted` | `YD 99:7` | A kosher utensil that absorbed a small amount of issur may be used initially when normally used with abundant heter, because it cannot impart taste. | abundant_use_vessel_permitted | no |
| `claim_yd_99_7_minuscule_absorption_even_ben_yomo_permitted` | `YD 99:7` | A pot, jug, or similar vessel with only trace absorbed issur may be used initially even when ben yomo, because it cannot impart taste. | minuscule_absorption_even_ben_yomo_permitted | no |
| `claim_yd_99_7_small_quantity_use_vessel_forbidden` | `YD 99:7` | A utensil sometimes used with small quantities may not be used even with abundant heter, lest one use it with a small amount and receive taste. | small_quantity_use_vessel_forbidden | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_7.xlog`
- `xlog/scenarios/smicha86/u05/yd_99/seif_7/*.xlog`
- `xlog/evidence/smicha86/u05/yd_99/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_99/smicha86_u05_s99_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Abundant-use and trace-absorption vessels permit initial use, while small-quantity-use vessels are forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing required legal conditions produce no YD 99:7 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Ben yomo status does not block trace-absorption permission, while the small-quantity-use decree forbids even current abundant use. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The small-quantity-use decree limits broad abundant-use permission for vessels used with small amounts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_99/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_99/seif_7/explain/*.json`
- Regression evidence: 82 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_99/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_99/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s99_seif_7"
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
