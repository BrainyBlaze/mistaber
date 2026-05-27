# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_5`
- Branch: `encode/smicha86/u06/yd-101/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:5` | `xlog/evidence/smicha86/u06/yd_101/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:5` | `xlog/evidence/smicha86/u06/yd_101/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_5_gizzard_not_presentable` | `YD 101:5` | Mechaber treats a gizzard as lacking presentable-piece status. | gizzard_exclusion | no |
| `claim_yd_101_5_other_innards_not_presentable` | `YD 101:5` | Mechaber treats other innards as lacking presentable-piece status. | other_innards_exclusion | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_5/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_5/**`
- `xlog/tools/run_xlog_slice_validation.py`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
The validation report generator was corrected to report auto-reused predicates from the slice grounding ledger instead of a static predicate list.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Gizzard and other innards produce Mechaber non-presentability outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A generic organ candidate without the source-backed categories produces no YD 101:5 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | A gizzard tagged as a presentable candidate still follows the source-specific non-presentability rule. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A gizzard under presentable-piece pressure does not receive a fabricated presentable-piece non-nullification outcome; the source itself contains no authority dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, and support links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_5/explain/*.json`
- Regression evidence: 91 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s101_seif_5"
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
