# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_6`
- Branch: `encode/smicha86/u02/yd-91/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 91:6` | `xlog/evidence/smicha86/u02/yd_91/seif_6/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_91_6_nonfat_contact_peeling_suffices`, `claim_yd_91_6_fatty_piece_forbids_both_entirely` |
| `Shulchan Arukh, Yoreh De'ah 91:6` | `xlog/evidence/smicha86/u02/yd_91/seif_6/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 91:6` | `xlog/evidence/smicha86/u02/yd_91/seif_6/sources/seif-links.json` | Commentary and link inventory, including YD 105 cross-reference | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_6_nonfat_contact_peeling_suffices` | `YD 91:6` | Kelipah-only suffices only when neither contacted piece is fatty. | boundary | no |
| `claim_yd_91_6_fatty_piece_forbids_both_entirely` | `YD 91:6` | If one contacted piece is fatty, that piece and the neighboring piece are entirely forbidden because fat spreads. | rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_6.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_6/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_6/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Fatty contact forbids the fatty piece and neighboring piece entirely. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Nonfat contact receives kelipah-only and no entire-forbidden fatty outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | The boundary switches from kelipah-only to entire-forbidden when one piece is fatty. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Fatty contact limits the nonfat kelipah-only boundary via `exception_to/2`. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_6/explain/*.json`
- Regression evidence: 30 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u02/yd_91/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_6"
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
