# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_3`
- Branch: `encode/smicha86/u05/yd-98/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:3` | `xlog/evidence/smicha86/u05/yd_98/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:3` | `xlog/evidence/smicha86/u05/yd_98/seif_3/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_3_spill_exception_limits_prior_leniencies` | `YD 98:3` | YD 98:2 spilled-mixture leniencies apply only when the mixture spilled. | spill_scope_limit_for_prior_leniency | no |
| `claim_yd_98_3_present_unmeasurable_mixture_forbidden` | `YD 98:3` | A forbidden/permitted mixture that is before us and cannot be measured is forbidden. | present_unmeasurable_mixture_prohibition | no |
| `claim_yd_98_3_rabbinic_prohibition_still_forbidden` | `YD 98:3` | The present-unmeasurable prohibition applies even when the underlying prohibition is rabbinic. | rabbinic_present_unmeasurable_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_3.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_3/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Present forbidden/permitted mixture that cannot be measured is forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Spilled known-majority case is outside the present-before-us prohibition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rabbinic prohibition remains forbidden; measurable present mixture is outside this rule. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Spilled-mixture leniency boundary is distinguished from present unmeasurable prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_3/explain/*.json`
- Regression evidence: 69 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_3"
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
