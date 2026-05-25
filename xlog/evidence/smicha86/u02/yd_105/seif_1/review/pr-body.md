# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_1`
- Branch: `encode/smicha86/u02/yd-105/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:1` | `xlog/evidence/smicha86/u02/yd_105/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_1_24h_cold_soak_like_cooked_forbids_all`, `claim_yd_105_1_less_than_24h_rinsing_sufficient`, `claim_yd_105_1_rema_outside_brine_forbidden_by_spread`, `claim_yd_105_1_outside_brine_lenient_view`, `claim_yd_105_1_uncertain_kavush_forbidden`, `claim_yd_105_1_meat_milk_uncertain_kavush_lenient`, `claim_yd_105_1_brine_vinegar_boiling_time_like_cooked`, `claim_yd_105_1_brine_vinegar_short_time_peel_only` |
| `Shulchan Arukh, Yoreh De'ah 105:1` | `xlog/evidence/smicha86/u02/yd_105/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:1` | `xlog/evidence/smicha86/u02/yd_105/seif_1/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_1_24h_cold_soak_like_cooked_forbids_all` | `YD 105:1` | A forbidden item soaked with permitted food for twenty-four hours in cold liquid is kavush, like cooked, and entirely forbidden. | rule | no |
| `claim_yd_105_1_less_than_24h_rinsing_sufficient` | `YD 105:1` | Less than twenty-four hours of cold soaking requires only rinsing. | boundary | no |
| `claim_yd_105_1_rema_outside_brine_forbidden_by_spread` | `YD 105:1` | Rema forbids even the portion outside the liquid when kavush is like cooked, because transfer spreads upward. | rule | no |
| `claim_yd_105_1_outside_brine_lenient_view` | `YD 105:1` | Rema records lenient authorities for the portion outside the liquid. | dispute | no |
| `claim_yd_105_1_uncertain_kavush_forbidden` | `YD 105:1` | Doubtful kavush is forbidden. | rule | no |
| `claim_yd_105_1_meat_milk_uncertain_kavush_lenient` | `YD 105:1` | Doubtful kavush of meat with milk is treated leniently because the Torah prohibition requires actual cooking. | exception | no |
| `claim_yd_105_1_brine_vinegar_boiling_time_like_cooked` | `YD 105:1` | Brine or vinegar soaking is like cooked if it lasts long enough to boil and begin cooking on fire. | rule | no |
| `claim_yd_105_1_brine_vinegar_short_time_peel_only` | `YD 105:1` | Brine or vinegar soaking below that threshold forbids only a peel thickness. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_1.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_1/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_1/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_1/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cold soaking for twenty-four hours is treated like cooked and forbidden entirely, while shorter cold soaking requires only rinsing. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Below-threshold cold or brine/vinegar soaking does not produce an entire-prohibition result. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Doubtful kavush is forbidden generally but lenient in meat-with-milk doubt, and brine/vinegar depends on the boiling threshold. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's outside-piece stringency and the recorded lenient view are represented as an authority conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_1/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/yd_87_seif_11/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_1"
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
