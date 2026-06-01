# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_4`
- Branch: `encode/smicha86/u04/yd-94/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:4` after the second-pass source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:4` | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | direct first-pass claims |
| `Shulchan Arukh, Yoreh De'ah 94:4` | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| Direct linked commentaries and super-commentaries | `xlog/evidence/smicha86/u04/yd_94/seif_4/sources/linked/` | 19 selected refs fetched; 0 skipped | source-chain claims |
| Upstream Torah, Mishnah, Talmud, and Rambam sources | `xlog/evidence/smicha86/u04/yd_94/seif_4/source-fetch-log.yaml` | 9 selected upstream refs fetched through Sefaria MCP | source-chain claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_94/seif_4/linked-source-selection.yaml` | Taz, Yad Avraham, Shakh, Baer Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Peri Megadim, Mateh Yehonatan, Deuteronomy, Mishnah Avodah Zarah, Avodah Zarah, and Rambam | all claims |

## Second-Pass Source Chain
- Selected linked refs: `19`; upstream refs: `9`; skipped refs: `0`.
- Added five source-chain claims for noten-taam-lifgam, pot-versus-spoon initial prohibition, after-fact reuse, other-foods/custom, and known-milk-measure boundaries.
- Source facts live in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4_sources.xlog`; the main law module contains law rules and source-chain outcomes only.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_4_non_ben_yomo_pot_and_food_permitted` | `YD 94:4` | If the spoon is not ben-yomo, the pot and food are permitted. | non_ben_yomo_permission | no |
| `claim_yd_94_4_spoon_initially_forbidden_for_meat_or_milk` | `YD 94:4` | The spoon is initially forbidden for use with meat or milk. | initial_spoon_reuse_prohibition | no |
| `claim_yd_94_4_non_ben_yomo_spoon_does_not_forbid_after_fact` | `YD 94:4` | After the fact, the non-ben-yomo spoon does not forbid later food into which it was inserted. | non_ben_yomo_after_fact_leniency | no |
| `claim_yd_94_4_source_chain_noten_taam_lifgam_boundary` | `Avodah Zarah 67b:3` | Torah, Mishnah Avodah Zarah, Avodah Zarah 67b, and Rambam ground non-ben-yomo leniency in noten taam lifgam and neveilah unfit for a resident alien. | source_chain_noten_taam_lifgam_boundary | no |
| `claim_yd_94_4_source_chain_spoon_vs_pot_initial_boundary` | `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 94:42:1` | Baer Hetev, Be'er HaGolah, Kaf HaChayim, Shakh, Gra, and Rambam distinguish the pot's impaired absorption from the spoon's initially beneficial absorption. | source_chain_spoon_vs_pot_initial_boundary | no |
| `claim_yd_94_4_source_chain_after_fact_reuse_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 94:14:1` | Taz, Shakh, Baer Hetev, Be'er HaGolah, Kaf HaChayim, Peri Megadim, and Rambam bound after-fact reuse by same type, original absorbed type, and other-food cases. | source_chain_after_fact_reuse_boundary | no |
| `claim_yd_94_4_source_chain_other_foods_custom_boundary` | `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 94:43:1` | Shakh, Peri Megadim, and Kaf HaChayim distinguish strict-law other-food permission from later custom stringency. | source_chain_other_foods_custom_boundary | no |
| `claim_yd_94_4_source_chain_known_milk_measure_boundary` | `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 94:46:1` | Kaf HaChayim and Peri Megadim preserve that if the absorbed milk amount is known, the measure is against that milk rather than the whole spoon. | source_chain_known_milk_measure_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_4/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_4/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Non-ben-yomo spoon permits the pot and food while the spoon remains initially forbidden. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ben-yomo spoon does not receive the non-ben-yomo permission or after-fact leniency outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-ben-yomo spoon reused after the fact remains initially forbidden but does not forbid the food; source-chain rows cover noten-taam-lifgam, pot-versus-spoon, after-fact reuse, other-foods/custom, and known-milk-measure boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | No authority dispute is encoded for this seif; any conflict row fails the scenario. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Eight source claims, twenty-nine source refs, and nine rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_4/explain/*.json`
- Regression directory: 46 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_4/regression/`; this slice-local validator run reports the regression gate as `not_run`.
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_4"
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
