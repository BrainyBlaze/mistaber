# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_1`
- Branch: `encode/smicha86/u06/yd-101/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:1` | `xlog/evidence/smicha86/u06/yd_101/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:1` | `xlog/evidence/smicha86/u06/yd_101/seif_1/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_1_presentable_piece_not_nullified_even_thousand` | `YD 101:1` | A piece fit to be served honorably is like a beriah and is not nullified even in one thousand. | presentable_piece_not_nullified | no |
| `claim_yd_101_1_benefit_prohibited_presentable_piece_not_nullified` | `YD 101:1` | A benefit-prohibited presentable piece remains not-nullified because nullification would make it permitted and fit to honor. | benefit_prohibited_presentable_piece | no |
| `claim_yd_101_1_rema_rabbinic_presentable_piece_not_nullified` | `YD 101:1` | Rema holds that even a rabbinically forbidden presentable piece is not nullified. | rema_rabbinic_presentable_piece | no |
| `claim_yd_101_1_rema_doubtful_presentability_lenient_even_biblical` | `YD 101:1` | Rema holds that doubt whether the piece is fit to honor is treated leniently even for biblical prohibition. | rema_doubtful_presentability_leniency | no |
| `claim_yd_101_1_scope_requires_presentable_piece` | `YD 101:1` | The seif's non-nullification rule is scoped to a piece fit for honorable serving. | application_conditions | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_1.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_1/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Presentable pieces are not nullified even in one thousand; benefit-prohibited and rabbinic presentable pieces receive their source-backed outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Mixtures without presentable-piece status do not produce YD 101:1 non-nullification outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema's doubtful-presentability case is treated leniently even under biblical prohibition. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A high-ratio mixture does not nullify a certain presentable piece and does not trigger doubtful-presentability leniency. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_1/explain/*.json`
- Regression evidence: 87 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s101_seif_1"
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
