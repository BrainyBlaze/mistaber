# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_2`
- Branch: `encode/smicha86/u01/yd-87/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_2/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:2` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_2_included_species`, `claim_yd_87_2_any_milk_source`, `claim_yd_87_2_common_case` |
| `Shulchan Arukh, Yoreh De'ah 87:2` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:2` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_2_included_species` | `YD 87:2` | The word kid is not specific; ox, sheep, and goat are included. | rule | no |
| `claim_yd_87_2_any_milk_source` | `YD 87:2` | Mother's milk and other animal milk are both included. | rule | no |
| `claim_yd_87_2_common_case` | `YD 87:2` | The verse speaks in the common case. | source rationale | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_2.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_2/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_2/**`
- `xlog/tools/run_xlog_slice_validation.py`
- `xlog/VALIDATION_CONTRACT.md`
- `xlog/goal-ledger.yaml`

Public predicates used:

| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `source_claim` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `supports_claim` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `authority` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `world` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `holds_in` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `item` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `food` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `food_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `contains` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_2/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ox meat with non-mother animal milk is included. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Included meat without animal milk does not trigger this seif. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Goat with mother milk and sheep with other animal milk are both included. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The source contains no authority conflict for this inclusion rule. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_2/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_2/regression/seif_1/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `changes_requested`
- `domain_escalation_required`
