# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_7`
- Branch: `encode/smicha86/u02/yd-105/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:7` | `xlog/evidence/smicha86/u02/yd_105/seif_7/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_7_intrinsic_forbidden_piece_forbids_by_touch`, `claim_yd_105_7_absorbed_nonspreading_piece_does_not_forbid`, `claim_yd_105_7_absorbed_spreading_piece_forbids_touch`, `claim_yd_105_7_vessel_absorbed_issur_forbids_contact` |
| `Shulchan Arukh, Yoreh De'ah 105:7` | `xlog/evidence/smicha86/u02/yd_105/seif_7/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:7` | `xlog/evidence/smicha86/u02/yd_105/seif_7/sources/seif-links.json` | Commentary and link inventory | same |

## Second-Pass Source Chain
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_7/linked-source-selection.yaml`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u02/yd_105/seif_7/second-pass-outcomes.yaml`
- Selected linked sources: 57; skipped linked sources: 10
- Mandatory re-encoding status: source-chain-expanded, with source claims and provenance scenario refreshed.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_7_intrinsic_forbidden_piece_forbids_by_touch` | `YD 105:7` | A forbidden piece forbids another piece by touch only when the prohibition is intrinsic, such as neveilah or meat with milk. | rule | no |
| `claim_yd_105_7_absorbed_nonspreading_piece_does_not_forbid` | `YD 105:7` | A piece forbidden only by absorbed non-spreading prohibition from elsewhere does not forbid another piece, even if roasted together. | exception | no |
| `claim_yd_105_7_absorbed_spreading_piece_forbids_touch` | `YD 105:7` | A piece with absorbed naturally spreading prohibition, such as fat, forbids another piece in roast, hot-hot contact, or lower-hot upper-cold contact. | exception | no |
| `claim_yd_105_7_vessel_absorbed_issur_forbids_contact` | `YD 105:7` | Rema limits the two-piece rule because a vessel that absorbed prohibition forbids permitted food touching it even when the absorbed prohibition is not fatty. | gloss_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_7.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_7/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_7/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_7/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Intrinsic forbidden-piece contact forbids the touched piece. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Absorbed non-spreading prohibition in a piece does not forbid the touched piece, even when roasted together. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Absorbed naturally spreading prohibition transfers in roast, hot-hot, and lower-hot upper-cold contacts. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The Rema vessel exception and the two-piece non-transfer rule are represented without conflict facts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_7/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_7/regression/yd_105_seif_6/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_7"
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
