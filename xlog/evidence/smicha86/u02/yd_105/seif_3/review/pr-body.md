# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_3`
- Branch: `encode/smicha86/u02/yd-105/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:3` | `xlog/evidence/smicha86/u02/yd_105/seif_3/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_3_hot_lower_permitted_forbids_all`, `claim_yd_105_3_hot_lower_forbidden_forbids_all`, `claim_yd_105_3_upper_hot_lower_cold_peel_only`, `claim_yd_105_3_rema_kli_rishon_scope`, `claim_yd_105_3_rema_kli_sheni_no_prohibition`, `claim_yd_105_3_rema_adjacent_both_hot_all_forbidden`, `claim_yd_105_3_rema_adjacent_one_cold_peel_contact`, `claim_yd_105_3_rema_food_in_vessel_tataah_gavar`, `claim_yd_105_3_rema_lamp_pouring_forbidden`, `claim_yd_105_3_rema_lamp_bedieved_no_concern` |
| `Shulchan Arukh, Yoreh De'ah 105:3` | `xlog/evidence/smicha86/u02/yd_105/seif_3/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:3` | `xlog/evidence/smicha86/u02/yd_105/seif_3/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_3_hot_lower_permitted_forbids_all` | `YD 105:3` | Forbidden food into hot permitted food in first-utensil heat is entirely forbidden because the lower item dominates. | rule | no |
| `claim_yd_105_3_hot_lower_forbidden_forbids_all` | `YD 105:3` | Cold permitted food into hot forbidden food is entirely forbidden. | rule | no |
| `claim_yd_105_3_upper_hot_lower_cold_peel_only` | `YD 105:3` | Upper hot and lower cold requires only peel thickness, even if the upper hot item is forbidden. | boundary | no |
| `claim_yd_105_3_rema_kli_rishon_scope` | `YD 105:3` | Rema scopes the preceding heat-transfer rule to first-utensil heat. | condition | no |
| `claim_yd_105_3_rema_kli_sheni_no_prohibition` | `YD 105:3` | Rema says second-utensil contact does not prohibit at all. | exception | no |
| `claim_yd_105_3_rema_adjacent_both_hot_all_forbidden` | `YD 105:3` | Adjacent foods both hot from first-utensil heat are entirely forbidden. | rule | no |
| `claim_yd_105_3_rema_adjacent_one_cold_peel_contact` | `YD 105:3` | If one adjacent food is cold, the permitted food needs peeling at the contact place. | boundary | no |
| `claim_yd_105_3_rema_food_in_vessel_tataah_gavar` | `YD 105:3` | Food placed in an opposite-status vessel also follows tataah-gavar. | rule | no |
| `claim_yd_105_3_rema_lamp_pouring_forbidden` | `YD 105:3` | Initially, one may not pour permitted fat into a burning lamp with forbidden fat. | lchatchila guidance | no |
| `claim_yd_105_3_rema_lamp_bedieved_no_concern` | `YD 105:3` | Post facto, there is no concern for that lamp case. | exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_3.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_3/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_3/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_3/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Lower hot first-utensil cases dominate and forbid the whole mixture. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Second-utensil contact does not prohibit and does not require peeling. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Upper-hot/lower-cold, adjacent contact, vessel contact, and lamp lchatchila-bedieved boundaries are distinguished. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's first-utensil scope and second-utensil exception are represented without collapsing the conditions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_3/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_3/regression/yd_105_seif_2/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_3"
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
