# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_9`
- Branch: `encode/smicha86/u01/yd-87/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_9/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:9`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:9` | `xlog/evidence/smicha86/u01/yd_87/seif_9/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_9_stomach_milk_not_milk_permitted`, `claim_yd_87_9_forbidding_view`, `claim_yd_87_9_rema_custom_forbids` |
| `Shulchan Arukh, Yoreh De'ah 87:9` | `xlog/evidence/smicha86/u01/yd_87/seif_9/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:9` | `xlog/evidence/smicha86/u01/yd_87/seif_9/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_9_stomach_milk_not_milk_permitted` | `YD 87:9` | Milk found in the stomach is not milk, so meat may be cooked in it, even in its liquid part. | rule | no |
| `claim_yd_87_9_forbidding_view` | `YD 87:9` | Some authorities forbid cooking meat with milk found in the stomach. | dispute | no |
| `claim_yd_87_9_rema_custom_forbids` | `YD 87:9` | Rema records that the custom follows the forbidding view. | authority rule | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_9.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_9/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_9/**`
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
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `exception_to` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_9.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records XLOG run and explain status.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_9/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Mechaber permits stomach milk with meat because it is not considered milk, while the forbidding view prohibits. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Rema custom-context stomach milk is prohibited and has no Rema-world permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | The liquid part of stomach milk is included in the permission/dispute, while ordinary milk is not covered by this permissive rule. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The Mechaber permission, forbidding view, and Rema custom are represented as an explicit authority conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_9/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_9/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_9/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_9/regression/seif_8/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_9/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_9"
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
