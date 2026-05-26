# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_5`
- Branch: `encode/smicha86/u04/yd-96/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 96` | `xlog/evidence/smicha86/u04/yd_96/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_96_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 96:5` | `xlog/evidence/smicha86/u04/yd_96/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 96:5` | `xlog/evidence/smicha86/u04/yd_96/seif_5/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_96_5_squash_cut_with_meat_knife_permitted_with_dairy_after_scraping` | `YD 96:5` | Squash cut with a meat knife may be eaten with dairy after scraping the cut surface. | squash_meat_knife_scraping_permission | no |
| `claim_yd_96_5_turnip_cut_with_meat_knife_needs_only_rinsing` | `YD 96:5` | Turnip cut with a meat knife may be eaten with dairy after rinsing only. | turnip_meat_knife_rinsing_permission | no |
| `claim_yd_96_5_radish_cut_after_turnip_permitted_after_rinsing` | `YD 96:5` | A radish cut after a turnip may be eaten with dairy after rinsing. | radish_after_turnip_rinsing_permission | no |
| `claim_yd_96_5_rema_turnip_only_not_other_foods` | `YD 96:5` | Rema limits the taste-nullification role to turnip, not vegetables, bread, or other foods. | rema_turnip_only_limitation | no |
| `claim_yd_96_5_rema_radish_after_turnip_once_unless_turnip_between_each_cut` | `YD 96:5` | Rema permits only one radish cut after turnip unless turnip is cut between each radish cut. | rema_repeated_radish_cut_limitation | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_5.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Squash after scraping and turnip after rinsing are permitted with dairy. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Squash without scraping is not permitted by this seif. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | A single radish cut after turnip is permitted after rinsing. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's turnip-only and repeated-cut limitations are visible. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_5/explain/*.json`
- Regression evidence: 63 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_96/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s96_seif_5"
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
