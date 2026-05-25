# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_5`
- Branch: `encode/smicha86/u01/yd-87/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_5/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:5` | `xlog/evidence/smicha86/u01/yd_87/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_5_complete_egg_with_milk`, `claim_yd_87_5_yolk_only_no_cooking_with_milk`, `claim_yd_87_5_yolk_only_afterward_milk_permitted` |
| `Shulchan Arukh, Yoreh De'ah 87:5` | `xlog/evidence/smicha86/u01/yd_87/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:5` | `xlog/evidence/smicha86/u01/yd_87/seif_5/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_5_complete_egg_with_milk` | `YD 87:5` | Completed poultry eggs with white and yolk may be eaten with milk, even when attached by sinews. | rule | no |
| `claim_yd_87_5_yolk_only_no_cooking_with_milk` | `YD 87:5` | Yolk-only poultry eggs may not be cooked with milk. | rule | no |
| `claim_yd_87_5_yolk_only_afterward_milk_permitted` | `YD 87:5` | After eating yolk-only eggs alone, cheese or milk may be eaten afterward. | exception | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_5.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_5/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_5/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_5/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Completed poultry eggs with white and yolk may be eaten with milk. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Yolk-only poultry eggs may not be cooked with milk. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Completed poultry eggs remain permitted with milk even when attached by sinews. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The after-eating permission limits the cooking prohibition and introduces no conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_5/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_5/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_5/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_5/regression/seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_5/regression/seif_4/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `changes_requested`
- `domain_escalation_required`
