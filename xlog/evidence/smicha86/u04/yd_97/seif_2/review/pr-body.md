# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_2`
- Branch: `encode/smicha86/u04/yd-97/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_97_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 97:2` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 97:2` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_97_2_tail_fat_smeared_oven_bread_requires_internal_white_hot` | `YD 97:2` | Bread may not be baked in a tail-fat-smeared oven before internal white-hot heating. | tail_fat_smeared_oven_bread_prohibition_before_kashering | no |
| `claim_yd_97_2_internal_white_hot_permits_bread_after_kashering` | `YD 97:2` | Internal white-hot heating permits bread baking after a tail-fat smear. | internal_white_hot_kashering_permit | no |
| `claim_yd_97_2_bukhya_external_heating_not_sufficient` | `YD 97:2` | External heating is insufficient for a bukhya or similar earthenware baking surface smeared with tail fat. | external_heating_insufficient_for_bukhya | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_2.xlog`
- `xlog/scenarios/smicha86/u04/yd_97/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_97/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Tail-fat-smeared oven bread is forbidden before internal white-hot heating; external-heated bukhya remains forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Clean-oven bread is outside this seif's restriction. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Internal white-hot heating permits; external heating alone does not. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The source-level boundary between prohibition, internal remedy, and external-heating insufficiency is visible. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_2/explain/*.json`
- Regression evidence: 65 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_97/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s97_seif_2"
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
