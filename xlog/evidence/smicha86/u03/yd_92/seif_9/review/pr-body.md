# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_9`
- Branch: `encode/smicha86/u03/yd-92/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_9/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:9`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:9` | `xlog/evidence/smicha86/u03/yd_92/seif_9/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_9_tallow_candle_drip_requires_scraping_only`, `claim_yd_92_9_hot_molten_tallow_drip_requires_hagalah` |
| `Shulchan Arukh, Yoreh De'ah 92:9` | `xlog/evidence/smicha86/u03/yd_92/seif_9/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:9` | `xlog/evidence/smicha86/u03/yd_92/seif_9/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_9_tallow_candle_drip_requires_scraping_only` | `YD 92:9` | A tallow candle made like a wax candle drips on a vessel and scraping is sufficient. | vessel_remediation_rule | no |
| `claim_yd_92_9_hot_molten_tallow_drip_requires_hagalah` | `YD 92:9` | A hot molten tallow drop on a vessel requires hagalah. | vessel_remediation_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_9.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_9/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_9/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_9.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Tallow candle made like wax candle drips on a vessel and requires scraping only. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Hot molten tallow on a vessel requires hagalah and rejects the scraping-only outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Wax-like candle form and hot molten heat are separate remediation boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_9/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_9/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_9/explain/*.json`
- Regression evidence: 41 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_9/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_9/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_9"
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
