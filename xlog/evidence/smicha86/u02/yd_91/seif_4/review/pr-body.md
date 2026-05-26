# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_4`
- Branch: `encode/smicha86/u02/yd-91/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:4` | `xlog/evidence/smicha86/u02/yd_91/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_4_hot_or_hot_lower_mixture_all_forbidden`, `claim_yd_91_4_hot_upper_on_cold_lower_requires_peeling`, `claim_yd_91_4_rema_cooked_without_required_peeling_permitted_bedieved`, `claim_yd_91_4_both_cold_requires_rinsing_then_permitted` |
| `Shulchan Arukh, Yoreh De'ah 91:4` | `xlog/evidence/smicha86/u02/yd_91/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:4` | `xlog/evidence/smicha86/u02/yd_91/seif_4/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_4_hot_or_hot_lower_mixture_all_forbidden` | `YD 91:4` | Both-hot contact and cold-upper into hot-lower contact are entirely forbidden because the lower item prevails. | rule | no |
| `claim_yd_91_4_hot_upper_on_cold_lower_requires_peeling` | `YD 91:4` | Hot upper on cold lower requires peeling the meat; remaining meat and all milk are permitted. | boundary | no |
| `claim_yd_91_4_rema_cooked_without_required_peeling_permitted_bedieved` | `YD 91:4` | Rema permits after the fact if the meat required peeling but was cooked unpeeled. | exception | no |
| `claim_yd_91_4_both_cold_requires_rinsing_then_permitted` | `YD 91:4` | Both-cold contact requires rinsing the meat and is then permitted. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_4/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Both-hot and hot-lower cases are fully forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Both-cold contact is rinsed and permitted. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Hot upper on cold lower requires peeling with permitted remainder and milk. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema after-the-fact permission for cooked-without-peeling is queryable. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_4/explain/*.json`
- Regression evidence: 28 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u02/yd_91/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_4"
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
