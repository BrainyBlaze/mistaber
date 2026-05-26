# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_7`
- Branch: `encode/smicha86/u05/yd-98/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 98` | `xlog/evidence/smicha86/u05/yd_98/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_98_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 98:7` | `xlog/evidence/smicha86/u05/yd_98/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 98:7` | `xlog/evidence/smicha86/u05/yd_98/seif_7/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_98_7_egg_with_chick_requires_sixty_one_measure` | `YD 98:7` | An egg containing a chick cooked with other eggs requires sixty-one to nullify its emission. | chick_egg_sixty_one_measurement | no |
| `claim_yd_98_7_egg_with_blood_drop_requires_sixty_one_measure` | `YD 98:7` | An egg containing a blood drop cooked with other eggs requires sixty-one to nullify its emission. | blood_drop_egg_sixty_one_measurement | no |
| `claim_yd_98_7_sixty_one_measure_nullifies_emission` | `YD 98:7` | The sixty-one measure is the nullification threshold for the forbidden egg emission. | exact_sixty_one_boundary | no |
| `claim_yd_98_7_less_than_sixty_one_measure_insufficient` | `YD 98:7` | Less than sixty-one is insufficient for the stated requirement. | below_threshold_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_7.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_7/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Chick and blood-drop egg cases with sixty-one produce the required and threshold-satisfied outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Plain egg and not-cooked-with-others cases do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Exact sixty-one satisfies; fewer than sixty-one is insufficient. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No authority conflict is recorded for this narrow source statement. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_7/explain/*.json`
- Regression evidence: 73 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_98/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_98/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s98_seif_7"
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
