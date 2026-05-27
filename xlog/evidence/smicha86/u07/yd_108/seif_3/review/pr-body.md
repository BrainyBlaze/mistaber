# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_3`
- Branch: `encode/smicha86/u07/yd-108/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:3` | `xlog/evidence/smicha86/u07/yd_108/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:3` | `xlog/evidence/smicha86/u07/yd_108/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_3_forbidden_fat_on_peel_prohibits_same_day_use` | `YD 108:3` | A ben-yomo oven peel or pan with forbidden fat residue may not be used that day for permitted food. | same_day_forbidden_residue_use_prohibition | no |
| `claim_yd_108_3_non_ben_yomo_peel_permitted_due_no_alternative` | `YD 108:3` | A non-ben-yomo oven peel or pan with forbidden fat residue may be used where there is no practical alternative. | non_ben_yomo_no_alternative_permission | no |
| `claim_yd_108_3_rema_ben_yomo_hagalah_not_effective` | `YD 108:3` | Rema rules that hagalah does not permit using the affected peel or pan while it is ben-yomo. | rema_hagalah_not_effective_ben_yomo | no |
| `claim_yd_108_3_rema_ben_yomo_scraping_not_effective` | `YD 108:3` | Rema rules that scraping or kelipah does not permit using the affected peel or pan while it is ben-yomo. | rema_scraping_not_effective_ben_yomo | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_3.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_3/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching same-day prohibition, non-ben-yomo permission, and Rema hagalah/scraping ineffectiveness produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Clean peel, non-ben-yomo without no-alternative condition, and cleaning attempts outside the ben-yomo condition do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates ben-yomo same-day prohibition from non-ben-yomo no-alternative permission and tests each Rema cleaning limitation. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the ben-yomo/non-ben-yomo boundary and that hagalah is not a substitute for non-ben-yomo status. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_3/explain/*.json`
- Regression evidence: 113 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_3/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_3/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The same-day prohibition for a forbidden-fat peel or pan is faithful.
- [ ] The non-ben-yomo permission and no-practical-alternative condition are faithful.
- [ ] The Rema statement that hagalah does not help while ben-yomo is faithful.
- [ ] The Rema statement that scraping or kelipah does not help while ben-yomo is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_3"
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
