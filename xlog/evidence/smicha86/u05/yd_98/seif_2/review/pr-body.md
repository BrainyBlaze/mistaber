# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_2`
- Branch: `encode/smicha86/u05/yd-98/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:2` | `xlog/evidence/smicha86/u05/yd_98/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:2` | `xlog/evidence/smicha86/u05/yd_98/seif_2/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_2_same_species_known_majority_permitted` | `YD 98:2` | Same-type unmeasurable spilled mixture is permitted when a permitted majority is known. | same_species_spill_known_majority_permission | no |
| `claim_yd_98_2_same_species_no_known_majority_forbidden` | `YD 98:2` | Same-type unmeasurable spilled mixture is forbidden when permitted majority is not known. | same_species_spill_unknown_majority_prohibition | no |
| `claim_yd_98_2_rema_same_species_by_name_not_taste` | `YD 98:2` | Rema follows same name, not taste similarity, for same-type status. | same_species_name_classification | no |
| `claim_yd_98_2_unlike_species_spilled_forbidden_even_majority` | `YD 98:2` | Unlike-type unmeasurable spilled mixture is forbidden even with known permitted majority. | unlike_species_spill_known_majority_prohibition | no |
| `claim_yd_98_2_mixed_species_same_type_majority_permitted` | `YD 98:2` | Mixed same/unlike case is permitted when same-type permitted majority is known by viewing unlike type as absent. | mixed_species_same_type_majority_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_2.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_2/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Same-type known majority and mixed same/unlike known same-type majority permissions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Measurable mixture is outside this seif's spilled-unmeasurable rule. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Unknown majority, unlike-type known majority, and Rema name-vs-taste classification boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Same spilled majority fact pattern changes outcome by species classification. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_2/explain/*.json`
- Regression evidence: 68 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_2"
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
