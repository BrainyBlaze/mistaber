# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_2`
- Branch: `encode/smicha86/u02/yd-105/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:2` | `xlog/evidence/smicha86/u02/yd_105/seif_2/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_2_kli_rishon_yad_soledet_cooks_forbids_all`, `claim_yd_105_2_kli_sheni_does_not_cook`, `claim_yd_105_2_kli_sheni_no_emit_absorb_view`, `claim_yd_105_2_kli_sheni_emit_absorb_peel_view`, `claim_yd_105_2_lchatchila_caution_for_kli_sheni`, `claim_yd_105_2_bedieved_rinse_sufficient` |
| `Shulchan Arukh, Yoreh De'ah 105:2` | `xlog/evidence/smicha86/u02/yd_105/seif_2/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:2` | `xlog/evidence/smicha86/u02/yd_105/seif_2/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_2_kli_rishon_yad_soledet_cooks_forbids_all` | `YD 105:2` | First-utensil yad-soledet heat cooks and forbids the whole mixture. | rule | no |
| `claim_yd_105_2_kli_sheni_does_not_cook` | `YD 105:2` | Second-utensil heat does not cook. | boundary | no |
| `claim_yd_105_2_kli_sheni_no_emit_absorb_view` | `YD 105:2` | One recorded view says a second utensil does not emit or absorb flavor. | dispute | no |
| `claim_yd_105_2_kli_sheni_emit_absorb_peel_view` | `YD 105:2` | Another recorded view says a second utensil emits and absorbs, requiring a peel thickness. | dispute | no |
| `claim_yd_105_2_lchatchila_caution_for_kli_sheni` | `YD 105:2` | Initially, it is proper to be concerned for the stricter second-utensil view. | lchatchila guidance | no |
| `claim_yd_105_2_bedieved_rinse_sufficient` | `YD 105:2` | Post facto, no peeling is required and rinsing is sufficient. | exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_2.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_2/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_2/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_2/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | First-utensil yad-soledet heat cooks and forbids entirely, while second-utensil heat does not cook. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A bedieved second-utensil case remains non-cooking and does not require a peel thickness. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | The same second-utensil absorption dispute has lchatchila caution but bedieved rinse-only permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The two recorded views about second-utensil emission and absorption are represented as an authority conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_2/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/yd_105_seif_1/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_2"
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
