# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_5`
- Branch: `encode/smicha86/u04/yd-94/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:5` after the second-pass source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:5` | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | direct first-pass claims |
| `Shulchan Arukh, Yoreh De'ah 94:5` | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| Direct linked commentaries and super-commentaries | `xlog/evidence/smicha86/u04/yd_94/seif_5/sources/linked/` | 52 selected refs fetched; 10 skipped after semantic triage | source-chain claims |
| Upstream Talmud, Rambam, and cross-Shulchan-Arukh sources | `xlog/evidence/smicha86/u04/yd_94/seif_5/source-fetch-log.yaml` | 6 selected upstream/cross refs fetched through Sefaria MCP | source-chain claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_94/seif_5/linked-source-selection.yaml` | Taz, Yad Avraham, Shakh, Baer Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Peri Megadim, Kereti, Rabbi Akiva Eiger, Arukh HaShulchan, Nekudot HaKesef, Chullin, Rambam, and YD 93/95 cross-sources | all claims |

## Second-Pass Source Chain
- Selected linked refs: `52`; upstream/cross refs: `6`; skipped refs: `10`.
- Source refs: `59`; Source claims: 13; Supports: 14.
- Added six source-chain claims for nat-bar-nat/new-pot, bedieved nat-bar-nat, sixty/spoon-touch, food-vessel custom, non-ben-yomo utensil custom, and actual-substance/water boundaries.
- Source facts live in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5_sources.xlog`; the main law module contains law rules and source-chain outcomes only.
- Adjacent seif-6 onion/vegetable material was fetched during triage but explicitly skipped instead of used as support for YD 94:5.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_5_new_pot_two_ben_yomo_spoons_without_sixty_restricted` | `YD 94:5` | A new pot with dairy then meat ben-yomo spoons and no sixty may not be used for meat or milk. | new_pot_two_spoon_restriction | no |
| `claim_yd_94_5_new_pot_other_foods_permitted` | `YD 94:5` | Other foods may be cooked in that pot because it was new. | new_pot_other_food_permission | no |
| `claim_yd_94_5_rema_bedieved_meat_or_milk_permitted_nat_bar_nat` | `YD 94:5` | Rema permits meat or milk cooked there after the fact because the taste is nat bar nat. | bedieved_nat_bar_nat_permission | no |
| `claim_yd_94_5_rema_one_ben_yomo_or_sixty_everything_permitted` | `YD 94:5` | In the vegetable/water pot case, one ben-yomo utensil or sixty makes everything permitted by law. | one_ben_yomo_or_sixty_permission | no |
| `claim_yd_94_5_rema_custom_food_follows_ben_yomo_utensil` | `YD 94:5` | The custom is to eat the food as the type of the ben-yomo utensil. | custom_food_status_stringency | no |
| `claim_yd_94_5_rema_custom_non_ben_yomo_utensil_forbidden` | `YD 94:5` | The custom is to forbid the non-ben-yomo utensil. | custom_non_ben_yomo_utensil_stringency | no |
| `claim_yd_94_5_rema_custom_only_stringency_law_permits_all` | `YD 94:5` | The custom is only a stringency because by law all of these cases are permitted. | custom_stringency_boundary | no |
| `claim_yd_94_5_source_chain_nat_bar_nat_new_pot_boundary` | `Chullin 111b` | Chullin, Rambam, YD 95, Gra, Shakh, Taz, Kaf HaChayim, Kereti, and Arukh HaShulchan frame the new-pot restriction as an initial-use boundary around permitted secondary/tertiary taste. | source_chain_nat_bar_nat_new_pot_boundary | no |
| `claim_yd_94_5_source_chain_bedieved_nat_bar_nat_boundary` | `Arukh HaShulchan YD 94:16` | The after-the-fact permission is grounded in nat-bar-nat once the absorbed taste passed through a permitted intermediary. | source_chain_bedieved_nat_bar_nat_boundary | no |
| `claim_yd_94_5_source_chain_sixty_and_spoon_touch_boundary` | `Taz YD 94:7` | The sixty clause permits the food, pot, and spoon and bounds concern that the spoon touched the pot body. | source_chain_sixty_and_spoon_touch_boundary | no |
| `claim_yd_94_5_source_chain_food_follows_ben_yomo_boundary` | `Baer Hetev YD 94:14` | The custom governs eating/transferring the food with the ben-yomo utensil type while the legal baseline remains permitted. | source_chain_food_follows_ben_yomo_boundary | no |
| `claim_yd_94_5_source_chain_non_ben_yomo_utensil_custom_boundary` | `Kaf HaChayim YD 93:16:1` | The non-ben-yomo utensil prohibition is Ashkenazic custom; strict law and Sephardic baseline permit the utensil/other foods. | source_chain_non_ben_yomo_utensil_custom_boundary | no |
| `claim_yd_94_5_source_chain_actual_substance_and_water_boundary` | `Shulchan Arukh YD 95:3` | YD 95 actual-substance/both-ben-yomo and water-only cases bound the YD 94:5 leniencies. | source_chain_actual_substance_and_water_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_5/**`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Rows | Run evidence |
| --- | --- | --- | --- | --- |
| positive | New pot with dairy then meat ben-yomo spoons and no sixty emits the meat/milk restriction and other-food permission. | XLOG constraints in scenario | `2` | `transcripts/positive.run.txt` |
| negative | One spoon insertion does not emit the two-spoon new-pot outcomes. | XLOG constraints in scenario | `0` | `transcripts/negative.run.txt` |
| boundary | Rema bedieved/custom rows plus six source-chain boundary outcomes are encoded. | XLOG constraints in scenario | `13` | `transcripts/boundary.run.txt` |
| conflict | The custom stringency is not modeled as an authority conflict; any conflict row fails the scenario. | XLOG constraints in scenario | `0` | `transcripts/conflict.run.txt` |
| provenance | Fifty-nine source refs, thirteen source claims, and fourteen rule-support facts are queryable. | XLOG constraints in scenario | `86` | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_5/explain/*.json`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_5 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_5 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_5 --module-path xlog/programs --memory-mb 16`
- Regression directory: 47 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_5/regression/`; this slice-local validator run reports the regression gate as `not_run`.
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source and source-chain expansion.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s94_seif_5"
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
