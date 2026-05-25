# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_4`
- Branch: `encode/smicha86/u01/yd-87/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_4/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:4` | `xlog/evidence/smicha86/u01/yd_87/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_4_human_milk_cooking_appearance`, `claim_yd_87_4_human_milk_fell_nullified`, `claim_yd_87_4_rema_impure_component_appearance`, `claim_yd_87_4_rema_domesticated_only`, `claim_yd_87_4_rema_fowl_no_concern` |
| `Shulchan Arukh, Yoreh De'ah 87:4` | `xlog/evidence/smicha86/u01/yd_87/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:4` | `xlog/evidence/smicha86/u01/yd_87/seif_4/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_4_human_milk_cooking_appearance` | `YD 87:4` | Cooking meat in human milk is forbidden because of appearance. | rule | no |
| `claim_yd_87_4_human_milk_fell_nullified` | `YD 87:4` | Human milk that fell into cooked food is nullified with no measure required. | exception | no |
| `claim_yd_87_4_rema_impure_component_appearance` | `YD 87:4` | Rema forbids deliberate cooking with non-kosher milk or non-kosher meat with kosher milk because of appearance. | authority rule | no |
| `claim_yd_87_4_rema_domesticated_only` | `YD 87:4` | Rema limits the appearance concern to domesticated animal meat. | condition | no |
| `claim_yd_87_4_rema_fowl_no_concern` | `YD 87:4` | Rema says there is no concern for fowl because its prohibition is rabbinic. | exception | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_4.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_4/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_4/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_4/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cooking meat in human milk is forbidden because of appearance. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Human milk that fell into meat food is nullified with no measure required. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rema's appearance concern applies to domesticated impure-component cases and not fowl. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's domesticated-meat appearance scope is authority-specific and introduces no conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_4/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_4/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_4/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_4/regression/seif_3/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u01_s87_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `changes_requested`
- `domain_escalation_required`
