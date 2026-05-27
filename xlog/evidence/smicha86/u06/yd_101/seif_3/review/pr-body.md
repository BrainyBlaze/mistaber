# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_3`
- Branch: `encode/smicha86/u06/yd-101/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:3` | `xlog/evidence/smicha86/u06/yd_101/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:3` | `xlog/evidence/smicha86/u06/yd_101/seif_3/sources/seif-translations.json` | English translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_3_feathered_chicken_nullified` | `YD 101:3` | A feathered chicken mixed among others is nullified because it is not fit for honorable serving in its current state. | feathered_chicken_not_presentable | no |
| `claim_yd_101_3_plucked_after_mixture_still_nullified` | `YD 101:3` | Removing feathers after the mixture does not retroactively create presentable-piece status for the feathered chicken. | post_mixture_preparation_boundary | no |
| `claim_yd_101_3_presentable_status_requires_cooked` | `YD 101:3` | Mechaber requires cooked status for a piece to count as fit for honorable serving. | cooked_status_condition | no |
| `claim_yd_101_3_whole_lamb_or_oversized_piece_not_presentable` | `YD 101:3` | Mechaber treats a whole lamb or an excessively large piece as not fit for honorable serving. | oversized_or_whole_item_exclusion | no |
| `claim_yd_101_3_rema_custom_follows_dissent_except_feathered_chicken` | `YD 101:3` | Rema records custom following the dissenting presentability view for these cases except that feathered chicken remains nullified. | rema_custom_and_dissent | no |
| `claim_yd_101_3_rema_scorched_head_or_feet_presentable_even_unsalted` | `YD 101:3` | Rema treats scorched head or feet as presentable even when they are still unsalted. | rema_preparation_boundary | no |
| `claim_yd_101_3_rema_low_importance_feet_and_poultry_head_nullified` | `YD 101:3` | Rema excludes low-importance feet and poultry heads from presentable-piece status and treats them as nullified. | rema_low_importance_exclusion | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_3.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_3/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | conflict predicate | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Feathered chicken, post-mixture plucking, uncooked piece, and low-importance Rema cases produce nullification or non-presentability outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A generic item without source-backed YD 101:3 facts produces no outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema treats scorched head or feet as presentable even when unsalted. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Whole lamb carries Mechaber exclusion, Rema custom non-nullification, and an explicit conflict relation. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims, support links, and the conflict relation are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_3/explain/*.json`
- Regression evidence: 89 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_3/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s101_seif_3"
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
