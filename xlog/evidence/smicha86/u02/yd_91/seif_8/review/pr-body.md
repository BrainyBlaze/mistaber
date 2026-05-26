# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_8`
- Branch: `encode/smicha86/u02/yd-91/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:8`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:8` | `xlog/evidence/smicha86/u02/yd_91/seif_8/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_8_salted_meat_milk_eating_only`, `claim_yd_91_8_soaked_meat_milk_eating_only` |
| `Shulchan Arukh, Yoreh De'ah 91:8` | `xlog/evidence/smicha86/u02/yd_91/seif_8/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:8` | `xlog/evidence/smicha86/u02/yd_91/seif_8/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_8_salted_meat_milk_eating_only` | `YD 91:8` | Meat with milk that becomes forbidden through salting is forbidden for eating but not forbidden for benefit. | boundary | no |
| `claim_yd_91_8_soaked_meat_milk_eating_only` | `YD 91:8` | Meat with milk that becomes forbidden through soaking or pickling is forbidden for eating but not forbidden for benefit. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_8.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_8/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_8/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_8.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Salted meat with milk is forbidden for eating and permitted for benefit. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A benefit question for salted meat with milk must not produce a benefit-forbidden outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Soaked or pickled meat with milk is forbidden for eating and permitted for benefit. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A case with both salted and soaked transfer receives both eating-forbidden and benefit-permitted outcomes, with no benefit-forbidden outcome. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_8/explain/*.json`
- Regression evidence: 32 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u02/yd_91/seif_8/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_8/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_8"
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
