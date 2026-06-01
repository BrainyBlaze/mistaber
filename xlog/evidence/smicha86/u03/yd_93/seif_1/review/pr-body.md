# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s93_seif_1`
- Branch: `encode/smicha86/u03/yd-93/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_93/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 93:1` after the second-pass source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 93:1` | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | direct first-pass claims |
| `Shulchan Arukh, Yoreh De'ah 93:1` | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| Direct linked commentaries and upstream refs | `xlog/evidence/smicha86/u03/yd_93/seif_1/sources/linked/` | 90 selected refs fetched; 2 cross-siman quoting links skipped with reasons | source-chain claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u03/yd_93/seif_1/linked-source-selection.yaml` | Taz, Tur, Shakh, Rivash, Ba'er Hetev, Kaf HaChayim, Rambam, Gra, Be'er HaGolah, Pitchei Teshuva, Chullin, Semag, Peri Megadim, Kereti, Peleti, RAE, Ben Ish Hai, Nekudot HaKesef | all claims |

## Second-Pass Source Chain
- Selected linked refs: `90`; upstream linked refs: `5`; skipped refs: `2`.
- Added five source-chain claims for absorbed taste/measure, non-ben-yomo reuse, lid cleanability custom, steam heat-threshold, and hot-lid/cold-pot kelipah boundaries.
- Source facts live in `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1_sources.xlog`; the main law module contains law rules and source-chain outcomes only.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_93_1_meat_pot_not_for_milk` | `Shulchan Arukh, Yoreh De'ah 93:1` | A pot in which meat was cooked may not be used to cook milk. | initial_utensil_prohibition | no |
| `claim_yd_93_1_within_24h_milk_cooked_forbidden_by_taste` | `Shulchan Arukh, Yoreh De'ah 93:1` | If milk was cooked in a meat pot within twenty-four hours, the cooked food is forbidden because the pot giv... | ben_yomo_absorbed_taste_rule | no |
| `claim_yd_93_1_rema_measure_against_entire_pot` | `Shulchan Arukh, Yoreh De'ah 93:1` | Rema says the required measure is against the entire pot. | measurement_gloss | no |
| `claim_yd_93_1_after_24h_food_permitted_bad_taste` | `Shulchan Arukh, Yoreh De'ah 93:1` | If twenty-four hours passed before cooking in the meat pot, the taste is detrimental and the cooked food is... | non_ben_yomo_food_permission | no |
| `claim_yd_93_1_after_24h_pot_forbidden_for_meat_or_milk` | `Shulchan Arukh, Yoreh De'ah 93:1` | Even after twenty-four hours, the pot may not be used to cook either meat or milk. | utensil_reuse_restriction | no |
| `claim_yd_93_1_rema_other_foods_permitted` | `Shulchan Arukh, Yoreh De'ah 93:1` | Rema permits cooking other foods in the pot. | other_food_permission | no |
| `claim_yd_93_1_lid_same_as_pot` | `Shulchan Arukh, Yoreh De'ah 93:1` | The rule of a pot lid is like the rule of the pot itself. | lid_equivalence_rule | no |
| `claim_yd_93_1_lid_non_ben_yomo_custom_stringency` | `Shulchan Arukh, Yoreh De'ah 93:1` | Some are stringent with a non-ben-yomo lid and treat it as if it were ben-yomo; Rema records that as a cust... | custom_stringency | no |
| `claim_yd_93_1_non_ben_yomo_lid_need_loss_leniency` | `Shulchan Arukh, Yoreh De'ah 93:1` | Where there is another basis for leniency, Shabbat need, or loss, a non-ben-yomo lid may be permitted like ... | custom_stringency_exception | no |
| `claim_yd_93_1_hot_meat_lid_on_dairy_pot_both_hot_forbids_both_with_food` | `Shulchan Arukh, Yoreh De'ah 93:1` | If a hot lid from a meat pot is placed on a dairy pot and both are hot with food present, both are forbidden. | hot_lid_transfer_rule | no |
| `claim_yd_93_1_cold_lid_hot_pot_sweat_forbids_both_lower_dominates` | `Shulchan Arukh, Yoreh De'ah 93:1` | If the lid is cold and the pot hot, both are forbidden when steam begins under the lid because the lower it... | lower_dominates_steam_rule | no |
| `claim_yd_93_1_hot_lid_cold_pot_permits_with_kelipah` | `Shulchan Arukh, Yoreh De'ah 93:1` | If the lid is hot and the pot cold, everything is permitted, except the food requires kelipah when kelipah ... | hot_upper_cold_lower_boundary | no |
| `claim_yd_93_1_empty_pot_lid_contact_permitted` | `Shulchan Arukh, Yoreh De'ah 93:1` | If there is no food in the pot, everything is permitted because it is like two pots touching. | empty_pot_contact_permission | no |
| `claim_yd_93_1_source_chain_ben_yomo_taste_measure_boundary` | `Chullin 97a:4` | Chullin, Zevachim, Rambam, Shakh, Gra, and related commentaries anchor the within-twenty-four-hour meat-pot... | source_chain_absorbed_taste_measure_boundary | no |
| `claim_yd_93_1_source_chain_non_ben_yomo_reuse_boundary` | `Tur, Yoreh De'ah 93:1` | Tur, Rivash, Shakh, Gra, and later commentaries distinguish after-twenty-four-hour detrimental taste, which... | source_chain_non_ben_yomo_reuse_boundary | no |
| `claim_yd_93_1_source_chain_lid_custom_cleanability_boundary` | `Turei Zahav on Shulchan Arukh, Yoreh De'ah 93:2` | Taz, Shakh, Baer Hetev, Pitchei Teshuva, Kaf HaChayim, and Ben Ish Hai refine the non-ben-yomo lid stringen... | source_chain_lid_custom_cleanability_boundary | no |
| `claim_yd_93_1_source_chain_steam_hand_solderet_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 93:5:1` | Shakh, Peri Megadim, Baer Hetev, and Kaf HaChayim clarify that the cold-lid on hot-pot prohibition depends ... | source_chain_steam_heat_threshold_boundary | no |
| `claim_yd_93_1_source_chain_hot_cold_lid_kelipah_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 93:6:1` | Shakh, Issur VeHeter, Baer Hetev, Gra, Pitchei Teshuva, and later sources distinguish a hot lid on a cold p... | source_chain_hot_cold_lid_kelipah_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_93/seif_1/*.xlog`
- `xlog/evidence/smicha86/u03/yd_93/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Output rows | Run evidence |
| --- | --- | --- | --- | --- |
| positive | Within-24-hours meat-pot/dairy cooking prohibition and whole-pot measure. | XLOG constraints in scenario | 3 | `transcripts/positive.run.txt` |
| negative | Non-ben-yomo food permission with pot restriction and other-food permission. | XLOG constraints in scenario | 4 | `transcripts/negative.run.txt` |
| boundary | Lid equivalence, custom stringency, need/loss leniency, hot/cold transfer, kelipah, empty-pot, and source-chain boundaries. | XLOG constraints in scenario | 16 | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and rule-support facts are queryable. | XLOG constraints in scenario | 129 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_93/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_93/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_93/seif_1/explain/*.json`
- Regression evidence: 42 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_93/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_93/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s93_seif_1"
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
