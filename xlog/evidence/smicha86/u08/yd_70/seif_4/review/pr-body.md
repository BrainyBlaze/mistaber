# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_4`
- Branch: `encode/smicha86/u08/yd-70/seif-4-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_4/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/239

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:4` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:4 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:4` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_4_lean_pieces_klipah_only` | `YD 70:4` | Klipah-only treatment applies when both kosher/treifah pieces are lean. | lean_pieces_klipah_boundary | no |
| `claim_yd_70_4_one_fatty_piece_spreads_throughout` | `YD 70:4` | If one piece is fatty, the prohibition spreads throughout. | fatty_piece_spread | no |
| `claim_yd_70_4_kosher_fatty_treifah_lean_still_spreads` | `YD 70:4` | Whole-piece spread applies even when the treifah is lean and the kosher piece is fatty. | permitted_piece_fatty_still_spreads | no |
| `claim_yd_70_4_salted_treifah_below_lower_dominates` | `YD 70:4` | The fatty-spread rule is conditioned on salted treifah below because the lower item dominates. | lower_dominates_condition | no |
| `claim_yd_70_4_rema_practice_deferred_to_yd_105` | `YD 70:4` | Rema refers the practical custom to YD 105. | rema_cross_reference | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers lean klipah-only, fatty whole-piece spread, lower-dominates condition, and Rema YD 105 reference. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms fatty contact without salted treifah below does not trigger whole-piece spread. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates lean/fatty and lower-position boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-visible exceptions and conflicts for lean/fatty and lower-position boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_4/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_4/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The lean-pieces klipah-only boundary is faithful.
- [ ] The fatty-piece whole-spread escalation is faithful.
- [ ] The explicit kosher-fatty/treifah-lean case is faithful.
- [ ] The salted-treifah-below lower-dominates condition is faithful.
- [ ] Rema's YD 105 custom cross-reference is represented without overclaiming.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s70_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
  notes: ""
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`
