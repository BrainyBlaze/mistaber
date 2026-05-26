# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_7`
- Branch: `encode/smicha86/u04/yd-94/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:7` | `xlog/evidence/smicha86/u04/yd_94/seif_7/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_94_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 94:7` | `xlog/evidence/smicha86/u04/yd_94/seif_7/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 94:7` | `xlog/evidence/smicha86/u04/yd_94/seif_7/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_7_hot_meat_dairy_knife_no_sixty_forbidden` | `YD 94:7` | Hot meat cut with a dairy knife is entirely forbidden when there is not sixty against the cutting area. | hot_meat_dairy_knife_no_sixty_prohibition | no |
| `claim_yd_94_7_non_ben_yomo_or_uncertain_requires_klipah_only` | `YD 94:7` | A non-ben-yomo knife or uncertain ben-yomo status requires only klipah. | non_ben_yomo_or_uncertain_klipah_boundary | no |
| `claim_yd_94_7_rema_kli_rishon_ben_yomo_no_sixty_all_forbidden` | `YD 94:7` | Rema scopes the all-forbidden no-sixty rule to kli rishon meat with a ben-yomo knife. | kli_rishon_no_sixty_rema_scope | no |
| `claim_yd_94_7_rema_kli_rishon_knife_requires_hagalah` | `YD 94:7` | In that kli rishon no-sixty case, the knife requires hagalah. | kli_rishon_knife_hagalah | no |
| `claim_yd_94_7_rema_kli_sheni_meat_requires_klipah` | `YD 94:7` | Kli sheni meat requires klipah. | kli_sheni_meat_klipah | no |
| `claim_yd_94_7_rema_kli_sheni_knife_requires_ground_insertion` | `YD 94:7` | In the kli sheni case, the knife requires insertion into the ground. | kli_sheni_knife_ground_insertion | no |
| `claim_yd_94_7_custom_non_ben_yomo_scrape_for_fat` | `YD 94:7` | The custom is to scrape even with a non-ben-yomo knife because of knife fat. | non_ben_yomo_fat_scrape_custom | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_7.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_7/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_7/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Kli rishon hot meat cut with a ben-yomo dairy knife and no sixty emits total prohibition and knife hagalah. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | A has-sixty cutting-area case does not emit the no-sixty total prohibition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-ben-yomo, uncertain status, kli sheni, and custom scrape cases emit only their narrower treatment rows. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Vessel-status narrowing and custom scraping are not modeled as authority conflicts; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_7/explain/*.json`
- Regression evidence: 49 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_7/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_7"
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
