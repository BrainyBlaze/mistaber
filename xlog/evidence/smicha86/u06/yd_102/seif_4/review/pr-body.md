# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s102_seif_4`
- Branch: `encode/smicha86/u06/yd-102/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_102/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 102:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 102` | `xlog/evidence/smicha86/u06/yd_102/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_102_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 102:4` | `xlog/evidence/smicha86/u06/yd_102/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 102:4` | `xlog/evidence/smicha86/u06/yd_102/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_102_4_spoilage_excludes_dshylm` | `YD 102:4` | Spoilable food is not treated as davar sheyesh lo matirin. | spoilage_exclusion | no |
| `claim_yd_102_4_rema_taste_only_nullified` | `YD 102:4` | Rema limits non-nullification to intact issur or remaining substance; taste alone is nullified. | taste_only_nullification | no |
| `claim_yd_102_4_rema_non_intrinsic_absorbed_blood_nullified` | `YD 102:4` | Rema excludes non-intrinsic prohibitions, including unsalted meat forbidden by absorbed blood despite a roasting-permit argument. | non_intrinsic_absorbed_blood_exclusion | no |
| `claim_yd_102_4_rema_prior_unrecognized_nullified` | `YD 102:4` | Issur not recognizable before mixture is nullified even if it is davar sheyesh lo matirin. | prior_unrecognized_exclusion | no |
| `claim_yd_102_4_rema_vow_counts_for_vower` | `YD 102:4` | A vow-forbidden item mixed after the vow is davar sheyesh lo matirin for the vower because annulment is available. | vow_annulment_inclusion | no |
| `claim_yd_102_4_rema_temporary_permit_returns_forbidden_excluded` | `YD 102:4` | Rema excludes temporary-permit cases that return to prohibition, such as chametz on Pesach. | temporary_permit_exclusion | no |
| `claim_yd_102_4_dissent_temporary_permit_counts` | `YD 102:4` | Some authorities disagree and treat temporary-permit cases as davar sheyesh lo matirin. | temporary_permit_dissent | no |
| `claim_yd_102_4_rema_same_person_permit_required` | `YD 102:4` | Rema requires same-person future permissibility and excludes Shabbat-cooked food for the cook where it remains forbidden to that person. | same_person_permit_requirement | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_4.xlog`
- `xlog/scenarios/smicha86/u06/yd_102/seif_4/*.xlog`
- `xlog/evidence/smicha86/u06/yd_102/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Spoilage exclusion, taste-only nullification, and vow-annulment inclusion produce their expected outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing required davar-sheyesh-lo-matirin or annulment conditions produce no YD 102:4 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Remaining substance, absorbed-blood non-intrinsic prohibition, and prior non-recognizability hit distinct boundary outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Temporary-permit chametz has Rema and dissenting views, and same-person permissibility excludes Shabbat-cooked food for the cook. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, rule support, exception links, and conflict link are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_102/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_102/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_102/seif_4/explain/*.json`
- Regression evidence: 96 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_102/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_102/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, conflict, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s102_seif_4"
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
