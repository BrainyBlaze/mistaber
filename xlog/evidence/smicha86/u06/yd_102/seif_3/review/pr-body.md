# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s102_seif_3`
- Branch: `encode/smicha86/u06/yd-102/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_102/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 102:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 102` | `xlog/evidence/smicha86/u06/yd_102/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_102_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 102:3` | `xlog/evidence/smicha86/u06/yd_102/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 102:3` | `xlog/evidence/smicha86/u06/yd_102/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_102_3_utensil_mixture_nullified_majority` | `YD 102:3` | A utensil forbidden through absorbed issur, mixed among other utensils and not recognizable, is nullified by majority. | utensil_mixture_majority_nullification | no |
| `claim_yd_102_3_hagalah_expense_excludes_dshylm` | `YD 102:3` | The utensil is not treated as davar sheyesh lo matirin because making it permitted requires hagalah expense. | hagalah_expense_exclusion | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_3.xlog`
- `xlog/scenarios/smicha86/u06/yd_102/seif_3/*.xlog`
- `xlog/evidence/smicha86/u06/yd_102/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Unrecognized absorbed-issur utensil mixture with majority and hagalah expense receives not-davar-sheyesh-lo-matirin and majority-permission outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Unrelated or insufficient utensil-mixture facts produce no YD 102:3 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Hagalah expense alone excludes davar sheyesh lo matirin, while majority permission still requires majority and expense together. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Hagalah expense is recorded as an `exception_to` the prior in-hand/no-loss scope and blocks positive davar sheyesh lo matirin classification pressure. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support links, and exception link are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_102/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_102/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_102/seif_3/explain/*.json`
- Regression evidence: 95 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_102/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_102/seif_3/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s102_seif_3"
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
