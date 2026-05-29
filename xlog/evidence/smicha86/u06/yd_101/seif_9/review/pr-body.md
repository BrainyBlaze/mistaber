# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_9`
- Branch: `encode/smicha86/u06/yd-101/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_9/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:9`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_9/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_9_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:9` | `xlog/evidence/smicha86/u06/yd_101/seif_9/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:9` | `xlog/evidence/smicha86/u06/yd_101/seif_9/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_9_unknown_treifah_head_requires_fitting` | `YD 101:9` | A treifah sheep head with unknown source requires fitting the head to one sheep's neck as the identifying test. | head-neck identification method | no |
| `claim_yd_101_9_matching_head_neck_permits_others` | `YD 101:9` | If the fitted head and neck pieces are similar and align well, the other sheep may be permitted based on that proof. | matching head-neck permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_9.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_9/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_9/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_9.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Unknown treifah head is fitted to a neck; matching and well-aligned pieces permit the other sheep. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Known-source or non-treifah-head cases produce no YD 101:9 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Unknown-source cases require fitting, but permission is blocked without completed fit, similarity, and alignment. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mismatch pressure does not produce the unsupported permission outcome. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, and support links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_9/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_9/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_9/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_9/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s101_seif_9"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
