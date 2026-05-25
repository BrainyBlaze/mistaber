# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u01_s87_seif_11`
- Branch: `encode/smicha86/u01/yd-87/seif-11`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_11/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:11`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:11` | `xlog/evidence/smicha86/u01/yd_87/seif_11/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_11_kosher_stomach_skin_taste_forbids`, `claim_yd_87_11_kosher_stomach_skin_no_taste_permits`, `claim_yd_87_11_forbidden_stomach_skin_any_amount_forbids`, `claim_yd_87_11_intrinsic_forbidden_rennet_not_nullified`, `claim_yd_87_11_mixed_rennet_sixty_condition` |
| `Shulchan Arukh, Yoreh De'ah 87:11` | `xlog/evidence/smicha86/u01/yd_87/seif_11/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:11` | `xlog/evidence/smicha86/u01/yd_87/seif_11/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_11_kosher_stomach_skin_taste_forbids` | `YD 87:11` | Cheese set with skin of a kosher stomach is forbidden when it has meat taste. | rule | no |
| `claim_yd_87_11_kosher_stomach_skin_no_taste_permits` | `YD 87:11` | Cheese set with skin of a kosher stomach is permitted when it lacks meat taste. | boundary | no |
| `claim_yd_87_11_forbidden_stomach_skin_any_amount_forbids` | `YD 87:11` | Stomach skin from neveilah, tereifah, or a non-kosher animal forbids cheese in any amount. | rule | no |
| `claim_yd_87_11_intrinsic_forbidden_rennet_not_nullified` | `YD 87:11` | Rema explains that an intrinsically forbidden item used as sole rennet is not nullified even in one thousand. | rule | no |
| `claim_yd_87_11_mixed_rennet_sixty_condition` | `YD 87:11` | Rema limits the strict rennet rule when a permitted coagulant also acts; permission requires sixty against the forbidden coagulant. | exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_11.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_11/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_11/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `source_claim` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `supports_claim` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `authority` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `world` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `holds_in` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `item` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `exception_to` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_11.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u01/yd_87/seif_11/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Kosher stomach skin without meat taste is permitted, and mixed forbidden plus permitted coagulants are permitted with sixty. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Kosher stomach skin with meat taste and forbidden stomach skin in any amount are prohibited with no scenario-local permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Named forbidden stomach skins forbid at any amount; sole intrinsic forbidden rennet is not nullified even in one thousand; mixed coagulants below sixty are prohibited. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The Rema permitted-coagulant and sixty-ratio clause is represented as an exception to the sole forbidden rennet rule, without fabricating a dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_11/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_11/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_11/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_11/regression/seif_10/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_11/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_11"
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
