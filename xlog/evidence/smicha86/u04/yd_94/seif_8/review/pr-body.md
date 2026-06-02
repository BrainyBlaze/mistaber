# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_8`
- Branch: `encode/smicha86/u04/yd-94/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:8` together with the cited commentary and upstream source chain.
All source material was fetched through Sefaria MCP. Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Count | Used for claim ids |
| --- | --- | ---: | --- |
| Direct Shulchan Arukh text/translations/links | `sources/seif-text.json`, `sources/seif-translations.json`, `sources/seif-links.json` | 3 base artifacts | direct `claim_yd_94_8_*` ids |
| Selected linked commentaries/super-commentaries | `sources/linked/*.json`; see `linked-source-selection.yaml` | 21 selected linked refs | direct and source-chain claims |
| Upstream/cross-source texts | `tur_yoreh_deah_94.json`, `beit_yosef_yoreh_deah_94.json`, `chullin_111b.json`, `tosafot_on_chullin_111b.json`, `rosh_on_chullin_8_30.json`, `pesachim_76a.json`, `shulchan_arukh_yoreh_deah_69_16.json`, `shulchan_arukh_yoreh_deah_105_5.json`, `shulchan_arukh_yoreh_deah_105_7.json` | 9 upstream refs | source-chain claims |
| Skipped links | `linked-source-selection.yaml` | 0 skipped refs | all direct linked refs selected |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_8_moist_cheese_on_meat_pastry_requires_klipah_only` | `YD 94:8` | Moist cheese on meat pastry in the oven forbids only klipah. | moist_cheese_on_meat_pastry_klipah_only | no |
| `claim_yd_94_8_hot_cheese_in_ben_yomo_meat_bowl_requires_klipah_only` | `YD 94:8` | Hot cheese in a ben-yomo meat bowl forbids only klipah. | hot_cheese_in_ben_yomo_meat_bowl_klipah_only | no |
| `claim_yd_94_8_source_chain_no_duchka_no_knife_fat_boundary` | Beit Yosef/Taz/PM/AH | No knife pressure and no hidden knife fat distinguish this seif from YD 94:7. | source_chain_no_duchka_no_knife_fat_boundary | no |
| `claim_yd_94_8_source_chain_cheese_penetration_netilah_boundary` | Shakh/Kaf/AH | Cheese normally penetrates little, but the cheese side/fatty cases may need more than pastry klipah. | source_chain_cheese_penetration_netilah_boundary | no |
| `claim_yd_94_8_source_chain_dry_bowl_wet_bowl_boundary` | Shakh/Gra/Kaf/RAE/YD69/YD105 | Dry hot bowl contact is klipah; moisture can require netilah or sixty. | source_chain_dry_bowl_wet_bowl_boundary | no |
| `claim_yd_94_8_source_chain_nat_bar_nat_hot_contact_boundary` | Tosafot/Rosh Chullin/Pesachim | Bowl-contact source chain supplies the hot dry contact klipah boundary. | source_chain_nat_bar_nat_hot_contact_boundary | no |
| `claim_yd_94_8_source_chain_ashkenazi_yd105_stringency_boundary` | Kaf/PM/YD105 | Rema/Ashkenazi or fatty/YD105-style cases may be stricter; great loss can preserve the SA ruling. | source_chain_ashkenazi_yd105_stringency_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_8.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_8_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_8/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_8/**`

The source facts are isolated in `_sources.xlog`. The main program contains the law and source-chain boundary rules. Scenario files encode expectations with XLOG constraints; there is no separate script oracle for legal correctness.

## Validation Scenarios
| Scenario | Purpose | Validation model | Rows | Run evidence |
| --- | --- | --- | ---: | --- |
| positive | Moist cheese on meat pastry in the oven emits klipah-only. | XLOG constraints in scenario | 1 | `transcripts/positive.run.txt` |
| negative | Cold cheese in a non-meat bowl emits no hot ben-yomo bowl outcome. | XLOG constraints in scenario | 0 | `transcripts/negative.run.txt` |
| boundary | Hot cheese bowl plus five source-chain boundaries are represented. | XLOG constraints in scenario | 6 | `transcripts/boundary.run.txt` |
| conflict | Second-pass boundaries introduce no conflict rows. | XLOG constraints in scenario | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, claims, and support facts are queryable from the source module. | XLOG constraints in scenario | 45 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_8/explain/*.json`
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_94/seif_8/second-pass-outcomes.yaml`
- Source refs: `31`; Source claims: 7; Supports: 7.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_8 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_8 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_8 --module-path xlog/programs --memory-mb 16`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_8/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Direct and source-chain claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s94_seif_8"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- approved
- changes_requested
- rejected
- domain_escalation_required
