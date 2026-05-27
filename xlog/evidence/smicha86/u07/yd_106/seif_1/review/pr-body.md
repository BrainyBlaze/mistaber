# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s106_seif_1`
- Branch: `encode/smicha86/u07/yd-106/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_106/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 106:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 106` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_106_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 106:1` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 106:1` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_106_1_absorbed_piece_permits_pot_with_sixty_against_absorbed_issur` | `YD 106:1` | The pot contents are permitted when the pot plus the absorbed piece have sixty against the absorbed forbidden quantity. | baseline_rule | no |
| `claim_yd_106_1_absorbed_piece_itself_remains_forbidden` | `YD 106:1` | The absorbed piece itself remains forbidden even when the pot contents are permitted. | retained_prohibition | no |
| `claim_yd_106_1_dissolved_liquid_issur_all_permitted_after_sixty_increase` | `YD 106:1` | A dissolved liquid issur mixture becomes fully permitted when the permitted liquid is later increased to sixty against the issur. | dissolved_liquid_exception | no |
| `claim_yd_106_1_rema_dry_chann_piece_remains_forbidden_and_removed_if_known` | `YD 106:1` | Under the Rema custom, a dry initially forbidden piece remains forbidden despite sixty and must be removed when recognizable. | rema_custom_rule | no |
| `claim_yd_106_1_rema_unrecognized_dry_piece_nullified_if_not_presentable` | `YD 106:1` | Under the Rema custom, an unrecognized dry initially forbidden piece is nullified when it is not fit for honorable serving. | rema_dry_nullification_boundary | no |
| `claim_yd_106_1_rema_liquid_chann_all_permitted_with_sixty` | `YD 106:1` | Under the Rema custom, a liquid initially forbidden mixture is fully permitted when there is sixty against the forbidden quantity. | rema_liquid_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_106/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_106/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching absorbed-piece, dissolved-liquid, and Rema dry/liquid cases produce their encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing sixty, missing absorbed-piece status, missing Rema custom, missing not-presentable status, and missing liquid-sixty status do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates pot permission from piece prohibition, absorbed dry pieces from dissolved liquids, and recognized dry pieces from unrecognized non-presentable dry pieces. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-level boundaries between absorbed-piece retention and dissolved-liquid permission, and between Rema dry-piece and liquid-mixture rules. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and boundary conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_106/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_106/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_106/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_106/seif_1/explain/*.json`
- Regression evidence: 107 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_106/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_106/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_106/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Absorbed-piece pot permission and the piece's retained prohibition are faithful.
- [ ] Dissolved-liquid later-sixty permission is faithful.
- [ ] Rema dry/liquid distinctions are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s106_seif_1"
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
