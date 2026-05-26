# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_3`
- Branch: `encode/smicha86/u04/yd-96/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 96` | `xlog/evidence/smicha86/u04/yd_96/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_96_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 96:3` | `xlog/evidence/smicha86/u04/yd_96/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 96:3` | `xlog/evidence/smicha86/u04/yd_96/seif_3/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_96_3_spices_pounded_in_ben_yomo_meat_mortar_forbidden_with_dairy` | `YD 96:3` | Spices pounded in a same-day meat mortar may not be eaten with dairy. | ben_yomo_meat_mortar_spice_dairy_restriction | no |
| `claim_yd_96_3_rema_some_forbid_even_non_ben_yomo_meat_mortar` | `YD 96:3` | Rema records an opinion forbidding those spices with dairy even when the meat mortar was not ben-yomo. | rema_non_ben_yomo_meat_mortar_extension | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_3.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_3/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ben-yomo meat-mortar spices are forbidden with dairy. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Parve-mortar spices do not trigger the meat-mortar restriction. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-ben-yomo meat mortar follows Rema's recorded stricter opinion. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's non-ben-yomo extension is visible against the ben-yomo baseline. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_3/explain/*.json`
- Regression evidence: 61 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_96/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s96_seif_3"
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
