# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_1`
- Branch: `encode/smicha86/u04/yd-94/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:1` | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:1` | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:1` | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_1_spoon_inserted_measure_inserted_part` | `YD 94:1` | Opposite-kind spoon insertion is measured against the inserted spoon part. | inserted_part_measure_rule | no |
| `claim_yd_94_1_ben_yomo_requires_recent_first_utensil_use` | `YD 94:1` | Ben-yomo means used in a first utensil within twenty-four hours. | ben_yomo_condition | no |
| `claim_yd_94_1_metal_spoon_whole_spoon_view` | `YD 94:1` | Some say a metal spoon is measured entirely because part-heating heats the whole. | metal_spoon_stringent_view | no |
| `claim_yd_94_1_first_opinion_primary_custom` | `YD 94:1` | Rema says the first opinion is primary and customary. | custom_prefers_inserted_part | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ben-yomo spoon insertion emits inserted-part measure and ben-yomo condition rows. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Not-ben-yomo insertion emits no inserted-part or whole-spoon measure rows. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Metal-spoon yesh-omrim view and Rema custom preference are represented without a whole-spoon custom row. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the authority dispute between the whole-metal-spoon view and the custom-followed first opinion. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_1/explain/*.json`
- Regression evidence: 43 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_1"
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
