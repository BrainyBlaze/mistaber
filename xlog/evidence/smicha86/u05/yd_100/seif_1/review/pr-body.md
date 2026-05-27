# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s100_seif_1`
- Branch: `encode/smicha86/u05/yd-100/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_100/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 100:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 100` | `xlog/evidence/smicha86/u05/yd_100/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_100_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 100:1` | `xlog/evidence/smicha86/u05/yd_100/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 100:1` | `xlog/evidence/smicha86/u05/yd_100/seif_1/sources/seif-translations.json` | English and French translation payloads fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_100_1_beriah_not_nullified_even_thousand` | `YD 100:1` | A whole beriah satisfying the seif's criteria is not nullified even in one thousand. | beriah_not_nullified | no |
| `claim_yd_100_1_beriah_requires_life_status` | `YD 100:1` | Beriah status requires a thing that had life; a forbidden wheat grain is excluded. | beriah_condition | no |
| `claim_yd_100_1_beriah_requires_original_prohibition` | `YD 100:1` | Beriah status requires original prohibition from creation; a later-neveilah kosher bird and a stoned ox are excluded. | beriah_condition | no |
| `claim_yd_100_1_beriah_requires_name_preserving_wholeness` | `YD 100:1` | Beriah status requires a whole item whose identity-name would be lost if divided; forbidden fat is excluded. | beriah_condition | no |
| `claim_yd_100_1_rema_gid_hanasheh_whole_kaf_counts` | `YD 100:1` | Rema classifies the whole main gid hanasheh on the kaf, about four fingerbreadths wide, as a beriah. | rema_beriah_definition | no |

Note for reviewers: one translation payload appends a pot-lost sentence not present in the fetched Hebrew seif text; this slice does not encode that sentence.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_1.xlog`
- `xlog/scenarios/smicha86/u05/yd_100/seif_1/*.xlog`
- `xlog/evidence/smicha86/u05/yd_100/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_100/smicha86_u05_s100_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | True beriah examples are not nullified even in one thousand, and Rema's whole-kaf gid hanasheh gloss is classified as beriah. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing required beriah, mixture, or whole-gid conditions produce no YD 100:1 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Wheat, later-neveilah bird, stoned ox, and forbidden fat exercise the seif's explicit exclusions. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | A forbidden wheat grain in a thousand-to-one mixture remains excluded because it lacks life status. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_100/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_100/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_100/seif_1/explain/*.json`
- Regression evidence: 83 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u05/yd_100/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u05/yd_100/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u05_s100_seif_1"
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
