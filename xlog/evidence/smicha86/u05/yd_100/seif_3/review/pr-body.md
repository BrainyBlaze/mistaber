# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s100_seif_3`
- Branch: `encode/smicha86/u05/yd-100/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_100/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 100:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 100` | `xlog/evidence/smicha86/u05/yd_100/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_100_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 100:3` | `xlog/evidence/smicha86/u05/yd_100/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 100:3` | `xlog/evidence/smicha86/u05/yd_100/seif_3/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_100_3_lost_beriah_in_soup_pot_forbids_all` | `YD 100:3` | A beriah that fell into a pot of soup and was lost makes the whole contents forbidden. | lost_beriah_soup_pot_outcome | no |
| `claim_yd_100_3_scope_requires_soup_pot_fallen_beriah_lost` | `YD 100:3` | The seif's outcome is scoped to a soup-pot case with a beriah that fell in and was lost/unfindable. | application_conditions | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_3.xlog`
- `xlog/scenarios/smicha86/u05/yd_100/seif_3/*.xlog`
- `xlog/evidence/smicha86/u05/yd_100/seif_3/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | A beriah that fell into a pot of soup and was lost makes all contents forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing soup-pot, fallen-beriah, or lost/unfindable facts produce no YD 100:3 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | A found/recognized beriah in soup is outside this seif's lost-beriah outcome. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A high-ratio marker does not suppress the lost-beriah soup-pot prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_100/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_100/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_100/seif_3/explain/*.json`
- Regression evidence: 85 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_100/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_100/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s100_seif_3"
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
