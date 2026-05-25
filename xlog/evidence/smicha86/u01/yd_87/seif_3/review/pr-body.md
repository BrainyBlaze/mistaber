# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_3`
- Branch: `encode/smicha86/u01/yd-87/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_3/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:3` | `xlog/evidence/smicha86/u01/yd_87/seif_3/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_3_scope_pure_domesticated`, `claim_yd_87_3_impure_component_cook_benefit`, `claim_yd_87_3_wild_fowl_cook_benefit`, `claim_yd_87_3_wild_fowl_eating_rabbinic`, `claim_yd_87_3_fish_locust_no_rabbinic`, `claim_yd_87_3_rema_poultry_almond_milk`, `claim_yd_87_3_rema_domesticated_almond_marker` |
| `Shulchan Arukh, Yoreh De'ah 87:3` | `xlog/evidence/smicha86/u01/yd_87/seif_3/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:3` | `xlog/evidence/smicha86/u01/yd_87/seif_3/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_3_scope_pure_domesticated` | `YD 87:3` | The law applies only to kosher domesticated animal meat with kosher animal milk. | rule | no |
| `claim_yd_87_3_impure_component_cook_benefit` | `YD 87:3` | Kosher meat with non-kosher milk, or non-kosher meat with kosher milk, is permitted for cooking and benefit. | exception | no |
| `claim_yd_87_3_wild_fowl_cook_benefit` | `YD 87:3` | Wild animal meat and fowl with kosher milk are permitted for cooking and benefit. | exception | no |
| `claim_yd_87_3_wild_fowl_eating_rabbinic` | `YD 87:3` | Wild animal meat and fowl with kosher milk are prohibited to eat only rabbinically. | rule | no |
| `claim_yd_87_3_fish_locust_no_rabbinic` | `YD 87:3` | Fish and locusts with milk have no prohibition even rabbinically. | exception | no |
| `claim_yd_87_3_rema_poultry_almond_milk` | `YD 87:3` | Rema records the custom to put poultry in almond milk because the real-milk case is only rabbinic. | authority rule | no |
| `claim_yd_87_3_rema_domesticated_almond_marker` | `YD 87:3` | Rema requires almonds near almond milk served with domesticated meat because of appearance. | condition | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_3.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_3/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_3/**`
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
| `exception_to` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_3/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Kosher domesticated meat with kosher animal milk is in the prohibited scope. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Fish and locusts with milk have no rabbinic prohibition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Impure components, wild meat, and fowl sit at the scope boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema almond-milk rulings are authority-scoped and introduce no conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_3/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_3/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_3/regression/seif_2/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `changes_requested`
- `domain_escalation_required`
