# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s103_seif_1`
- Branch: `encode/smicha86/u06/yd-103/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Supersedes stale-base draft PR: #122
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_103/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 103:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 103` | `xlog/evidence/smicha86/u06/yd_103/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_103_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 103:1` | `xlog/evidence/smicha86/u06/yd_103/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 103:1` | `xlog/evidence/smicha86/u06/yd_103/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_103_1_pagum_taste_does_not_forbid` | `YD 103:1` | Spoiled forbidden taste does not prohibit the mixture. | noten_taam_lifgam_permission | no |
| `claim_yd_103_1_mixture_worsening_permits_even_self_enhancing` | `YD 103:1` | Even if the forbidden item is good by itself, the mixture is permitted when this mixture is worsened. | mixture_worsening_boundary | no |
| `claim_yd_103_1_rema_important_item_not_nullified` | `YD 103:1` | Rema excludes important items such as a beriah: if not spoiled in themselves, they are not nullified even in one thousand, despite worsening the dish. | important_item_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_1.xlog`
- `xlog/scenarios/smicha86/u06/yd_103/seif_1/*.xlog`
- `xlog/evidence/smicha86/u06/yd_103/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Pagum taste, mixture-only worsening, and Rema's important-item exception produce their expected outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Self-enhancing taste that does not worsen the mixture, and ordinary not-self-pagum items, produce no YD 103:1 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates intrinsic pagum taste, mixture-only worsening, self-pagum important items, and not-self-pagum important items. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber's general mixture-worsening permission is shown alongside Rema's important-item limitation. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, rule support, exception link, and conflict link are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_103/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_103/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_103/seif_1/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_103/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, conflict, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s103_seif_1"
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
