# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_8`
- Branch: `encode/smicha86/u05/yd-98/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:8`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_8/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_8_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:8` | `xlog/evidence/smicha86/u05/yd_98/seif_8/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:8` | `xlog/evidence/smicha86/u05/yd_98/seif_8/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_8_kachal_nullified_by_fifty_nine` | `YD 98:8` | Kachal or udder is nullified by a fifty-nine measure. | mechaber_kachal_fifty_nine_measure | no |
| `claim_yd_98_8_rema_current_issurim_nullified_in_sixty_except_chametz_wine` | `YD 98:8` | Rema: current ordinary prohibitions are nullified by sixty except chametz on Pesach and yayin nesech. | rema_current_issurim_sixty_rule_with_named_exceptions | no |
| `claim_yd_98_8_rema_sixty_rule_requires_no_discernible_taste` | `YD 98:8` | The sixty rule applies only when the issur does not impart discernible taste. | rema_no_discernible_taste_condition | no |
| `claim_yd_98_8_rema_taste_giving_intrinsic_issur_not_nullified_even_thousand` | `YD 98:8` | An intrinsically prohibited item that gives taste is not nullified even by a thousand while its taste remains. | rema_taste_giving_intrinsic_issur_exception | no |
| `claim_yd_98_8_rema_intrinsic_salt_spices_not_nullified_in_sixty` | `YD 98:8` | Intrinsically forbidden salt or spices made for taste are not nullified by sixty. | rema_taste_giving_salt_spices_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_8.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_8/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_8/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_8.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Kachal, ordinary sixty/no-taste, taste-giving intrinsic issur, and salt/spice cases produce the source outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete or non-triggering cases do not produce outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Exact thresholds and named exceptions behave according to the source. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Exceptions are not encoded as an authority dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_8/explain/*.json`
- Regression evidence: 74 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_8/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_8/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_8"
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
