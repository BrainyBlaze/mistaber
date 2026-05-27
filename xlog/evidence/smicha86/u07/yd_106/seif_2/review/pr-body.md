# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s106_seif_2`
- Branch: `encode/smicha86/u07/yd-106/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_106/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 106:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 106` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_106_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 106:2` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 106:2` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_106_2_no_remove_pot_contents_while_forbidden_piece_inside` | `YD 106:2` | When a forbidden-fat piece remains in a hot pot with sixty, no pot contents should be removed while the piece remains inside. | hot_pot_precaution | no |
| `claim_yd_106_2_no_remove_forbidden_piece_before_cooling` | `YD 106:2` | The forbidden-fat piece should not be removed first before the pot cools. | hot_piece_precaution | no |
| `claim_yd_106_2_leave_pot_until_cool_remedy` | `YD 106:2` | The Mechaber remedy is to leave the pot and its contents untouched until the pot cools. | cooling_remedy | no |
| `claim_yd_106_2_rema_remove_forbidden_piece_and_rest_permitted` | `YD 106:2` | Under the Rema custom, the forbidden piece is removed and the remaining pot contents are permitted. | rema_custom_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_106/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_106/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching hot-pot, cooling-remedy, and Rema custom cases produce their encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing sixty, missing forbidden-fat piece, incomplete cooling remedy, missing Rema custom, and missing sixty under Rema do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates hot-pot removal cautions from cooling remedy and the Rema removal/rest-permitted boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the Rema piece-removal custom as a source-level boundary against the Mechaber instruction not to remove the forbidden piece before cooling. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and boundary conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_106/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_106/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_106/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_106/seif_2/explain/*.json`
- Regression evidence: 108 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_106/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_106/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_106/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The Mechaber no-removal cautions are faithful.
- [ ] The leave-until-cool remedy is faithful.
- [ ] The Rema removal-and-rest-permitted boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s106_seif_2"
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
