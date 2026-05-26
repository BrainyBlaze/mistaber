# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_2`
- Branch: `encode/smicha86/u04/yd-94/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:2` | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:2` | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:2` | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_2_twice_inserted_without_interim_knowledge_requires_double_sixty` | `YD 94:2` | Spoon inserted twice without interim knowledge requires two times sixty. | double_sixty_measure_rule | no |
| `claim_yd_94_2_single_sixty_sufficient_view` | `YD 94:2` | Some say one measure of sixty is sufficient. | single_sixty_lenient_view | no |
| `claim_yd_94_2_custom_follows_single_sixty` | `YD 94:2` | Rema records that the custom follows the single-sixty measure. | accepted_custom_single_sixty | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Repeated insertion without interim knowledge emits the double-sixty row. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | One insertion emits neither repeated-insertion measure outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Custom repeated-insertion case emits double-sixty, single-sixty, and custom rows; known-between case emits neither measure. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the dispute between double-sixty and the single-sixty/custom positions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_2/explain/*.json`
- Regression evidence: 44 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_2"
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
