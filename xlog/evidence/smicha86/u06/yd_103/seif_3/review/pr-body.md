# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s103_seif_3`
- Branch: `encode/smicha86/u06/yd-103/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_103/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 103:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 103` | `xlog/evidence/smicha86/u06/yd_103/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_103_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 103:3` | `xlog/evidence/smicha86/u06/yd_103/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 103:3` | `xlog/evidence/smicha86/u06/yd_103/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_103_3_assisted_pagum_permits` | `YD 103:3` | A forbidden item that lacks independent power to spoil can still permit the mixture when another ingredient assists it in producing detrimental taste. | assisted_spoilage_permission | no |
| `claim_yd_103_3_salt_or_spice_assistance_example` | `YD 103:3` | Salt or crushed spice in the pot is the source's concrete assisting-factor example. | source_example | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_3.xlog`
- `xlog/scenarios/smicha86/u06/yd_103/seif_3/*.xlog`
- `xlog/evidence/smicha86/u06/yd_103/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_103/smicha86_u06_s103_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | The assisted-spoilage permission fires for the source's salt and crushed-spice examples. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing assister, non-detrimental taste, and missing forbidden-item condition produce no YD 103:3 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the general assisted-spoilage rule from independent spoilage and from the salt/spice examples. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A single Mechaber assisted-spoilage ruling is encoded with no authority conflict rows. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, rule support, and absence of conflict rows are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_103/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u06/yd_103/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_103/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_103/seif_3/explain/*.json`
- Regression evidence: 99 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_103/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u06/yd_103/seif_3/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_103/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s103_seif_3"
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
