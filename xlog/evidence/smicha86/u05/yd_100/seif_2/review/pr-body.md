# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s100_seif_2`
- Branch: `encode/smicha86/u05/yd-100/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_100/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 100:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 100` | `xlog/evidence/smicha86/u05/yd_100/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_100_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 100:2` | `xlog/evidence/smicha86/u05/yd_100/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 100:2` | `xlog/evidence/smicha86/u05/yd_100/seif_2/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_100_2_unrecognized_beriah_forbids_pieces` | `YD 100:2` | An unrecognized beriah cooked with permitted food forbids all pieces, while broth depends on taste. | unrecognized_beriah_outcome | no |
| `claim_yd_100_2_recognized_beriah_removed_requires_sixty` | `YD 100:2` | A recognizable beriah is removed, and remaining pieces and broth require sixty against it. | recognized_beriah_outcome | no |
| `claim_yd_100_2_gid_hanasheh_taste_exception` | `YD 100:2` | Gid hanasheh itself does not prohibit by taste because sinews do not impart taste. | gid_taste_exception | no |
| `claim_yd_100_2_gid_fat_requires_sixty` | `YD 100:2` | The fat of gid hanasheh prohibits by taste and requires sixty to permit the broth. | gid_fat_sixty_requirement | no |
| `claim_yd_100_2_thigh_with_gid_recognition_outcomes` | `YD 100:2` | A thigh cooked with gid follows recognition/removal and sixty-against-fat outcomes. | thigh_with_gid_case_outcomes | no |
| `claim_yd_100_2_dissolved_gid_requires_sixty` | `YD 100:2` | Dissolved unrecognizable gid requires sixty against the gid itself. | dissolved_gid_sixty_requirement | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_2.xlog`
- `xlog/scenarios/smicha86/u05/yd_100/seif_2/*.xlog`
- `xlog/evidence/smicha86/u05/yd_100/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Unrecognized beriah, recognized beriah, and thigh-with-gid cases produce the seif's required outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing recognition, cooking, taste, gid-fat, or sixty facts produce no YD 100:2 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Gid hanasheh itself does not forbid by taste, gid fat can forbid without sixty, and dissolved gid requires sixty. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The gid hanasheh taste exception limits generic taste prohibition, while gid fat still requires sixty. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_100/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_100/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_100/seif_2/explain/*.json`
- Regression evidence: 84 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_100/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_100/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s100_seif_2"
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
