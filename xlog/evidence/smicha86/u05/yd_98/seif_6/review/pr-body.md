# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_6`
- Branch: `encode/smicha86/u05/yd-98/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:6` | `xlog/evidence/smicha86/u05/yd_98/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:6` | `xlog/evidence/smicha86/u05/yd_98/seif_6/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_6_half_kezayit_issur_requires_sixty_half_kezayitim_heter` | `YD 98:6` | Half a kezayit of issur mixed into heter requires sixty half-kezayitim of heter. | proportional_sixty_measurement | no |
| `claim_yd_98_6_exact_sixty_half_kezayitim_satisfies_measure` | `YD 98:6` | Exactly sixty half-kezayitim is the satisfying threshold for the half-kezayit issur case. | exact_sixty_boundary | no |
| `claim_yd_98_6_less_than_sixty_half_kezayitim_insufficient` | `YD 98:6` | Less than sixty half-kezayitim is insufficient for the stated requirement. | below_threshold_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_6.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_6/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_6/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Half-kezayit issur with sixty half-kezayitim heter produces the required and satisfied-threshold outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete issur/heter measure facts do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Exact sixty satisfies; fewer than sixty is insufficient. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No authority conflict is recorded for this narrow source statement. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_6/explain/*.json`
- Regression evidence: 72 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_6"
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
