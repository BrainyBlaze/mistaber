# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_8`
- Branch: `encode/smicha86/u02/yd-105/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:8`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:8` | `xlog/evidence/smicha86/u02/yd_105/seif_8/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_8_mechaber_kidney_roasted_with_fat_kelipah`, `claim_yd_105_8_rema_custom_forbids_kidney_roasted_with_fat`, `claim_yd_105_8_cooked_kidney_becomes_neveilah_requires_sixty`, `claim_yd_105_8_diaphragm_membrane_same_law` |
| `Shulchan Arukh, Yoreh De'ah 105:8` | `xlog/evidence/smicha86/u02/yd_105/seif_8/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:8` | `xlog/evidence/smicha86/u02/yd_105/seif_8/sources/seif-links.json` | Commentary and link inventory | same |

## Second-Pass Source Chain
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_8/linked-source-selection.yaml`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u02/yd_105/seif_8/second-pass-outcomes.yaml`
- Selected linked sources: 22; skipped linked sources: 2
- Mandatory re-encoding status: source-chain-expanded, with source claims and provenance scenario refreshed.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_8_mechaber_kidney_roasted_with_fat_kelipah` | `YD 105:8` | Mechaber rules that a kidney roasted with its fat forbids only kelipah because the membrane separates. | rule | no |
| `claim_yd_105_8_rema_custom_forbids_kidney_roasted_with_fat` | `YD 105:8` | Rema records the accepted custom to forbid kidney roasted with its fat and treat it like forbidden fat roasted with meat. | authority_custom | no |
| `claim_yd_105_8_cooked_kidney_becomes_neveilah_requires_sixty` | `YD 105:8` | Rema rules that a kidney cooked with its fat becomes neveilah and requires sixty against the whole kidney. | rule | no |
| `claim_yd_105_8_diaphragm_membrane_same_law` | `YD 105:8` | Rema applies the same cooked-case law to the membrane on the diaphragm. | extension | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_8.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_8/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_8/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_8.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_8/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Rema's accepted custom forbids the roasted kidney-with-fat case. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Mechaber's membrane rule limits the roasted kidney case to kelipah without adding the Rema custom outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Cooking creates the whole-kidney sixty requirement, and the diaphragm membrane follows the same law. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The Mechaber kelipah rule and Rema accepted custom are represented as a conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_8/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_8/regression/yd_105_seif_7/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_8/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_8"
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
