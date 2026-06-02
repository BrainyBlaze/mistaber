# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_7`
- Branch: `encode/smicha86/u04/yd-94/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:7` together with the cited commentary and upstream source chain.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Count | Used for claim ids |
| --- | --- | ---: | --- |
| Direct Shulchan Arukh text/translations/links | `sources/seif-text.json`, `sources/seif-translations.json`, `sources/seif-links.json` | 3 base artifacts | direct `claim_yd_94_7_*` ids |
| Selected linked commentaries/super-commentaries | `sources/linked/*.json`; see `linked-source-selection.yaml` | 62 selected linked refs | direct and source-chain claims |
| Upstream/cross-source texts | `sources/linked/tur_yoreh_deah_94.json`, `beit_yosef_yoreh_deah_94.json`, `issur_veheter_haarokh_37.json`, `haggahot_rabbeinu_peretz_on_sefer_mitzvot_katan_205.json`, Talmud/Tosafot/YD105/YD121 artifacts | 14 upstream refs | source-chain claims |
| Skipped links | `linked-source-selection.yaml` | 2 skipped refs | skip reasons recorded |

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
| `claim_yd_94_7_source_chain_duchka_hot_meat_absorption_boundary` | Shakh/Kaf/Gra/Tur/Rabbeinu Peretz | Knife pressure on hot meat drives absorption and is not reduced to tata'ah gavar or the slaughter-knife klipah case. | source_chain_duchka_hot_meat_absorption_boundary | no |
| `claim_yd_94_7_source_chain_cutting_area_measurement_boundary` | Taz/Shakh/Kaf/Kereti/Tur/Beit Yosef | The sixty calculation targets the cutting/contact area; unknown contact can extend practical concern to the ordinary blade. | source_chain_cutting_area_measurement_boundary | no |
| `claim_yd_94_7_source_chain_knife_residue_klipah_boundary` | Haggahot RP/Taz/Shakh/Gra/Kaf/RAE | The non-ben-yomo or uncertain-knife klipah rule is tied to ordinary fatty residue, with known-clean and after-cooking limits. | source_chain_knife_residue_klipah_boundary | no |
| `claim_yd_94_7_source_chain_kli_rishon_hagalah_boundary` | Issur VeHeter/Shakh/Gra/Kaf | First-vessel ben-yomo no-sixty is both a meat prohibition and knife-hagalah case. | source_chain_kli_rishon_hagalah_boundary | no |
| `claim_yd_94_7_source_chain_kli_sheni_davar_gush_dispute_boundary` | Taz/Shakh/Yad Avraham/Pitchei/Kaf/Arukh HaShulchan | Rema's kli-sheni leniency is disputed for davar gush, but later sources preserve the Rema case for need or bedieved. | source_chain_kli_sheni_davar_gush_dispute_boundary | no |
| `claim_yd_94_7_source_chain_ground_insertion_hard_cutting_boundary` | Avodah Zarah 76b/YD 121:7/Gra/Shakh/Kaf/Kereti | Knife cleanup is grounded in repeated insertion into hard ground and applies to hard or cold pressure-cutting contexts. | source_chain_ground_insertion_hard_cutting_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_7.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_7_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_7/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_7/**`

The source facts are isolated in `_sources.xlog`. The main program contains the law and source-chain boundary rules. Scenario files encode expectations with XLOG constraints; there is no separate script oracle for legal correctness.

## Validation Scenarios
| Scenario | Purpose | Validation model | Rows | Run evidence |
| --- | --- | --- | ---: | --- |
| positive | Kli rishon hot meat cut with a ben-yomo dairy knife and no sixty emits total prohibition and knife hagalah. | XLOG constraints in scenario | 3 | `transcripts/positive.run.txt` |
| negative | A has-sixty cutting-area case does not emit the no-sixty total prohibition. | XLOG constraints in scenario | 0 | `transcripts/negative.run.txt` |
| boundary | Non-ben-yomo, uncertain status, kli sheni, custom scrape, and six source-chain boundary cases are represented. | XLOG constraints in scenario | 11 | `transcripts/boundary.run.txt` |
| conflict | Vessel-status narrowing, residue handling, and source-chain dispute boundaries are not modeled as authority conflicts. | XLOG constraints in scenario | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and rule-support facts are queryable from the source module. | XLOG constraints in scenario | 102 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_7/explain/*.json`
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_94/seif_7/second-pass-outcomes.yaml`
- Source refs: `75`; Source claims: 13; Supports: 14.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_7 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_7 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_7 --module-path xlog/programs --memory-mb 16`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_7"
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
