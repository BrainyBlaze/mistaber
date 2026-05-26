# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_6`
- Branch: `encode/smicha86/u04/yd-94/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:6` | `xlog/evidence/smicha86/u04/yd_94/seif_6/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:6` | `xlog/evidence/smicha86/u04/yd_94/seif_6/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:6` | `xlog/evidence/smicha86/u04/yd_94/seif_6/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_6_absorbed_meat_measured_only_against_absorbed_meat` | `YD 94:6` | Known absorbed meat in onions or vegetables cooked in a dairy pot requires sixty only against the absorbed meat. | absorbed_meat_measurement_limit | no |
| `claim_yd_94_6_no_chanan_extension_because_all_permitted` | `YD 94:6` | Rema says chanan extension does not apply because everything remains permitted, so measurement is only against absorbed taste. | no_chanan_permitted_absorption_boundary | no |
| `claim_yd_94_6_water_between_cookings_not_measured` | `YD 94:6` | Water boiled in the dairy pot within twenty-four hours before meat is not the measure target. | water_intermediate_not_measure_target | no |
| `claim_yd_94_6_measure_only_against_milk_absorbed_by_pot` | `YD 94:6` | In that water-between-cookings case, measure only against milk absorbed by the pot. | absorbed_milk_measurement_limit | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_6.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_6/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_6/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Known absorbed meat in onions or vegetables cooked in a dairy pot emits the absorbed-meat-only measure and Rema's no-chanan boundary. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Unknown absorbed meat amount does not emit the known-amount measurement row. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Water boiled in a dairy pot before meat is excluded from measurement; milk absorbed by the pot remains the measure target. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The measurement narrowing is not modeled as an authority conflict; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_6/explain/*.json`
- Regression evidence: 48 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_6"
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
