# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s102_seif_1`
- Branch: `encode/smicha86/u06/yd-102/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_102/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 102:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 102` | `xlog/evidence/smicha86/u06/yd_102/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_102_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 102:1` | `xlog/evidence/smicha86/u06/yd_102/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 102:1` | `xlog/evidence/smicha86/u06/yd_102/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_102_1_same_kind_not_nullified` | `YD 102:1` | A davar sheyesh lo matirin is not nullified in same-kind mixtures whether whole or broken, even in one thousand. | same_kind_davar_sheyesh_lo_matirin_non_nullification | no |
| `claim_yd_102_1_doubtful_yom_tov_egg_forbidden` | `YD 102:1` | Even a doubtful Yom Tov-born egg mixed with others remains forbidden. | doubtful_yom_tov_egg_same_kind_forbidden | no |
| `claim_yd_102_1_unlike_kind_nullified_in_sixty` | `YD 102:1` | A davar sheyesh lo matirin mixed with a different kind is permitted when there is sixty times permitted food. | unlike_kind_sixty_nullification | no |
| `claim_yd_102_1_rema_improvement_use_not_nullified` | `YD 102:1` | Rema says whitening food or improving a pot with the egg is not nullified. | rema_improvement_use_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_1.xlog`
- `xlog/scenarios/smicha86/u06/yd_102/seif_1/*.xlog`
- `xlog/evidence/smicha86/u06/yd_102/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Same-kind whole/broken non-nullification, doubtful egg prohibition, unlike-kind sixty nullification, and Rema improvement-use outcomes all fire. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ordinary issur and unlike-kind cases lacking sixty produce no YD 102:1 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Same-kind even in a thousand remains non-nullified; unlike-kind exact-sixty permits; less-than-sixty does not receive the sixty-nullification outcome. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema improvement-use qualification is recorded as an `exception_to` relation while the base Mechaber unlike-kind sixty rule remains queryable. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support links, and exception links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_102/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_102/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_102/seif_1/explain/*.json`
- Regression evidence: 93 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_102/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_102/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s102_seif_1"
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
