# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_4`
- Branch: `encode/smicha86/u04/yd-95/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95:4` | `xlog/evidence/smicha86/u04/yd_95/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_95_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:4` | `xlog/evidence/smicha86/u04/yd_95/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 95:4` | `xlog/evidence/smicha86/u04/yd_95/seif_4/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_4_ashes_before_dishes_permit_even_attached_fat` | `YD 95:4` | If ashes were put into the hot water before the pots or dishes were placed in it, the vessels are permitted even when fat is attached to them. | ashes_before_immersion_permission | no |
| `claim_yd_95_4_ashes_make_taste_impaired` | `YD 95:4` | The reason for the permission is that the ashes make the taste impaired. | ashes_taam_lifgam_rationale | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_4.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_4/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ashes before dishes permit vessels with attached fat. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ashes after dishes do not trigger the YD 95:4 permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Lack of sixty does not defeat the ash-before-dishes permission when ash makes the taste impaired. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The ash case is an exception to YD 95:3's attached-fat sixty requirement, not a conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_4/explain/*.json`
- Regression evidence: 55 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_4"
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
