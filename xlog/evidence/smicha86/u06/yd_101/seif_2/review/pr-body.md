# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_2`
- Branch: `encode/smicha86/u06/yd-101/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:2` | `xlog/evidence/smicha86/u06/yd_101/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:2` | `xlog/evidence/smicha86/u06/yd_101/seif_2/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_2_intrinsic_prohibition_required_for_presentable_status` | `YD 101:2` | A piece has presentable-piece status only when its prohibition is intrinsic to the piece itself. | intrinsic_prohibition_condition | no |
| `claim_yd_101_2_absorbed_taste_not_presentable_even_without_sixty` | `YD 101:2` | Absorbed forbidden taste does not create presentable-piece status, even without sixty-to-one nullification and even under the piece-becomes-forbidden view. | absorbed_taste_exclusion | no |
| `claim_yd_101_2_rema_unsalted_piece_nullified_absorbed_blood` | `YD 101:2` | Rema holds that an unsalted piece is nullified because its prohibition is absorbed blood, not intrinsic prohibition. | rema_absorbed_blood_exclusion | no |
| `claim_yd_101_2_rema_outer_layer_only_prohibition_nullified` | `YD 101:2` | Rema holds that outer-layer-only prohibition is nullified because the forbidden layer is not fit for honorable serving. | rema_outer_layer_exclusion | no |
| `claim_yd_101_2_scope_excludes_non_intrinsic_prohibition` | `YD 101:2` | The seif narrows presentable-piece non-nullification by excluding non-intrinsic prohibitions. | application_scope | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_2.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_2/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Intrinsic presentable pieces keep presentable-piece status; absorbed-taste, unsalted, and outer-layer cases produce nullification outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A merely presentable item without intrinsic or named non-intrinsic prohibition facts produces no YD 101:2 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Meat-with-milk is treated as an intrinsic prohibition example for presentable-piece status. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | An absorbed-taste case remains excluded even under the piece-becomes-forbidden view. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_2/explain/*.json`
- Regression evidence: 88 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s101_seif_2"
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
