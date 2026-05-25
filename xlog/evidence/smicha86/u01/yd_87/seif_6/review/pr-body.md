# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_6`
- Branch: `encode/smicha86/u01/yd-87/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_6/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:6` | `xlog/evidence/smicha86/u01/yd_87/seif_6/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_6_nonstandard_cooking_no_lashes`, `claim_yd_87_6_nonstandard_ingredients_exempt`, `claim_yd_87_6_male_milk_not_milk`, `claim_yd_87_6_dead_milk_whey_forbidden_like_milk`, `claim_yd_87_6_gentile_pot_stoking_stringency`, `claim_yd_87_6_mixed_dishwash_benefit_forbidden`, `claim_yd_87_6_ash_oven_vessel_stringency`, `claim_yd_87_6_after_fact_leniency` |
| `Shulchan Arukh, Yoreh De'ah 87:6` | `xlog/evidence/smicha86/u01/yd_87/seif_6/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:6` | `xlog/evidence/smicha86/u01/yd_87/seif_6/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_6_nonstandard_cooking_no_lashes` | `YD 87:6` | Smoked or Tiberias-hot-spring meat-with-milk cooking does not incur lashes. | boundary | no |
| `claim_yd_87_6_nonstandard_ingredients_exempt` | `YD 87:6` | Meat with whey, dead-animal milk, male milk, or blood with milk is exempt from meat-with-milk lashes. | boundary | no |
| `claim_yd_87_6_male_milk_not_milk` | `YD 87:6` | Rema treats male milk as not milk and non-forbidding when it falls into meat food. | exception | no |
| `claim_yd_87_6_dead_milk_whey_forbidden_like_milk` | `YD 87:6` | Rema treats dead-animal milk and whey like milk for food prohibition and initial cooking. | rule | no |
| `claim_yd_87_6_gentile_pot_stoking_stringency` | `YD 87:6` | Some say not to stoke a gentile pot that may alternate meat and milk cooking. | stringency | no |
| `claim_yd_87_6_mixed_dishwash_benefit_forbidden` | `YD 87:6` | Some say not to mix meat/dairy dishwashing water for animal benefit. | stringency | no |
| `claim_yd_87_6_ash_oven_vessel_stringency` | `YD 87:6` | Some say not to use vessels or winter-oven pots affected by common meat/milk residue. | stringency | no |
| `claim_yd_87_6_after_fact_leniency` | `YD 87:6` | Rema limits these stringencies after the fact and says one who is lenient loses nothing. | exception | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_6.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_6/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_6/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_6/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Dead-animal milk and whey are treated like milk for Rema's food and initial-cooking prohibitions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Male milk falling into meat food does not prohibit the food. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Nonstandard cooking processes and ingredient cases are exempt from meat-with-milk lashes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema stringencies and after-fact leniency are represented without an explicit conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_6/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_6/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_6/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_6/regression/seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_6/regression/seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_6/regression/seif_5/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_6"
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
