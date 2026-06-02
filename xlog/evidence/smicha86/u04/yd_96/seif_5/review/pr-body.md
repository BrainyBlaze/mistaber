# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_5`
- Branch: `encode/smicha86/u04/yd-96/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:5` after linked-commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
Primary text:
- `Shulchan Arukh, Yoreh De'ah 96` and `96:5`: `sources/siman-text.json`, `sources/seif-text.json`, `sources/seif-translations.json`

Major linked commentaries and later sources:
- Taz `96:14`
- Shakh `96:21-23`
- Ba'er Hetev `96:16-17`
- Kaf HaChayim `96:58-66`
- Beur HaGra `96:15-17`
- Be'er HaGolah `96:8-13`
- Pitchei Teshuva `96:5`
- Peri Megadim, Mishbezot Zahav `96:14` and Siftei Da'at `96:21-23`

Upstream sources fetched through Sefaria MCP:
- Torah: `Exodus 23:19`, `Exodus 34:26`, `Deuteronomy 14:21`
- Mishnah: `Mishnah Chullin 8:1`
- Talmud: `Chullin 111b:18`, `Chullin 112a:1-2`, `Avodah Zarah 39a:12`
- Rambam: `Mishneh Torah, Forbidden Foods 9:1`, `9:24`
- `Tur, Yoreh De'ah 96`, `Beit Yosef, Yoreh De'ah 96`, `Shulchan Arukh, Yoreh De'ah 103:6`

No direct HTTP source text or copied external source text was used.

## Legal Claim Table
| Claim id | Source basis | Claim summary | Encoding role |
| --- | --- | --- | --- |
| `claim_yd_96_5_squash_cut_with_meat_knife_permitted_with_dairy_after_scraping` | `YD 96:5` | Squash cut with a meat knife may be eaten with dairy after scraping the cut surface. | direct permission |
| `claim_yd_96_5_turnip_cut_with_meat_knife_needs_only_rinsing` | `YD 96:5` | Turnip cut with a meat knife may be eaten with dairy after rinsing only. | direct permission |
| `claim_yd_96_5_radish_cut_after_turnip_permitted_after_rinsing` | `YD 96:5` | A radish cut after a turnip may be eaten with dairy after rinsing because turnip taste nullifies knife taste. | direct permission |
| `claim_yd_96_5_rema_turnip_only_not_other_foods` | `YD 96:5` | Rema limits the taste-nullification role to turnip, not bread, vegetables, or other foods. | Rema scope limitation |
| `claim_yd_96_5_rema_radish_after_turnip_once_unless_turnip_between_each_cut` | `YD 96:5` | Rema permits only one radish cut after turnip unless turnip is cut between each radish cut. | Rema repeated-cut limitation |
| `claim_yd_96_5_source_chain_squash_scraping_moisture_boundary` | Shakh/Taz/Ba'er Hetev/Kaf HaChayim/Chullin/Rambam/Tur/Beit Yosef | Moist squash can smear residue through rinsing; scraping is sufficient and less than peeling. | source-chain moisture boundary |
| `claim_yd_96_5_source_chain_turnip_unusual_taste_nullification` | Kaf HaChayim/Shakh/Chullin/Be'er HaGolah/Gra | Turnip's unusual taste nullifies knife taste. | source-chain taste-nullification rule |
| `claim_yd_96_5_source_chain_radish_after_turnip_lchatchila_and_rinsing_boundary` | Shakh/Ba'er Hetev/Kaf HaChayim/Peri Megadim/Chullin | Radish after turnip is permitted with rinsing, rinsing is a stringency, and intentionally cutting turnip first to enable radish is not permitted. | source-chain boundary |
| `claim_yd_96_5_source_chain_turnip_only_excludes_other_foods` | Rema/Kaf HaChayim/Be'er HaGolah/Gra | Bread, vegetables, fruit, and other foods do not clear the knife for later sharp food. | turnip-only boundary |
| `claim_yd_96_5_source_chain_issur_knife_boundary` | Kaf HaChayim/YD 103/Avodah Zarah/Chullin | The turnip leniency is bounded to a meat knife and does not clear an issur knife before mixture. | issur-knife boundary |
| `claim_yd_96_5_source_chain_upstream_squash_turnip_radish_baseline` | Torah/Mishnah/Talmud/Rambam/Tur/Beit Yosef/YD 103 | Upstream sources establish the meat-milk, sharp-food, and knife-taste baseline behind this seif. | upstream baseline |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_5.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_5/**`

Second-pass changes:
- Added `source_chain` authority/world facts using existing canonical predicates.
- Added six source-chain claims, conditions, supports, and outcomes.
- Added boundary coverage for squash moisture/scraping, turnip unusual-taste nullification, radish-after-turnip rinsing as humra, lchatchila turnip-cutting restriction, turnip-only scope, issur-knife exclusion, and upstream baselines.
- Added conflict coverage for meat-knife leniency versus issur-knife boundary.

## Validation Scenarios
| Scenario | Purpose | Rows | Run evidence |
| --- | --- | --- | --- |
| positive | Squash and turnip direct permissions plus source-chain moisture and taste-nullification outcomes. | 4 | `transcripts/positive.run.txt` |
| negative | Squash without scraping receives no outcome. | 0 | `transcripts/negative.run.txt` |
| boundary | Radish after turnip, rinsing-humra source-chain boundary, and upstream baseline. | 4 | `transcripts/boundary.run.txt` |
| conflict | Rema limits, lchatchila turnip-cutting, issur-knife boundary, and conflicts. | 9 | `transcripts/conflict.run.txt` |
| provenance | All 11 claims and 11 support facts are queryable. | 22 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_5/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_5/explain/*.json`
- Source-chain selection: `xlog/evidence/smicha86/u04/yd_96/seif_5/linked-source-selection.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_96/seif_5/second-pass-outcomes.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_5/evidence-manifest.yaml`
- Direct scenario rows: positive 4, negative 0, boundary 4, conflict 9, provenance 22.
- Source refs: 37. Source claims: 11. Supports: 11. Selected linked sources: 32. Selected upstream sources: 13. Skipped after fetch: 0.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s96_seif_5 --evidence-dir xlog/evidence/smicha86/u04/yd_96/seif_5 --scenario-dir xlog/scenarios/smicha86/u04/yd_96/seif_5 --module-path xlog/programs --memory-mb 16`

Machine status: `pass`.

## Reviewer Checklist
- [ ] Selected linked and upstream sources are sufficient.
- [ ] New source-chain claims match the fetched commentary/upstream sources.
- [ ] XLOG rules encode claims without unsupported assumptions.
- [ ] Authority, conflict, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s96_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
