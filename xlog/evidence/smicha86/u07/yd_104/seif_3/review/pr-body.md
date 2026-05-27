# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s104_seif_3`
- Branch: `encode/smicha86/u07/yd-104/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_104/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 104:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 104` | `xlog/evidence/smicha86/u07/yd_104/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_104_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 104:3` | `xlog/evidence/smicha86/u07/yd_104/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 104:3` | `xlog/evidence/smicha86/u07/yd_104/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_104_3_repulsive_creatures_dissolved_permitted_with_majority` | `YD 104:3` | Repulsive creatures that dissolved into cooked food are permitted when the permitted food is the majority over them. | baseline_rule | no |
| `claim_yd_104_3_filter_when_possible` | `YD 104:3` | When checking and filtering are possible, the mixture must be checked and filtered. | procedural_requirement | no |
| `claim_yd_104_3_rema_vinegar_beer_caution_like_mouse` | `YD 104:3` | Rema requires caution for repulsive creatures in vinegar or beer like the mouse-in-beer-or-vinegar case. | rema_scope_limit | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_3.xlog`
- `xlog/scenarios/smicha86/u07/yd_104/seif_3/*.xlog`
- `xlog/evidence/smicha86/u07/yd_104/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Majority permission, possible filtering, and Rema vinegar/beer caution fire for source-matching repulsive-creature cases. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing majority, missing repulsive-creature status, missing possible-filtering condition, and non-beer/vinegar medium do not trigger the slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates majority permission from no-majority cases, filterable from unfilterable cases, and vinegar/beer caution from general mixtures. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the Rema vinegar/beer caution as a source-level scope limit on the general majority-permission rule. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, and the vinegar/beer scope-limit conflict fact are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_104/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_104/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_104/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_104/seif_3/explain/*.json`
- Regression evidence: 106 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_104/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_104/seif_3/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_104/seif_3/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Majority permission, filtering requirement, and vinegar/beer caution handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s104_seif_3"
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
