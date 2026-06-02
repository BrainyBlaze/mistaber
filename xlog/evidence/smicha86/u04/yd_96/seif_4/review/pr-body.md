# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_4`
- Branch: `encode/smicha86/u04/yd-96/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:4` after linked-commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
Primary text:
- `Shulchan Arukh, Yoreh De'ah 96` and `96:4`: `sources/siman-text.json`, `sources/seif-text.json`, `sources/seif-translations.json`

Major linked commentaries and later sources:
- Taz `96:11-13`
- Shakh `96:20`
- Ba'er Hetev `96:14-15`, plus cross-link `YD 114:13`
- Kaf HaChayim `96:53-57`
- Beur HaGra `96:14`
- Be'er HaGolah `96:7`
- Peri Megadim, Mishbezot Zahav `96:11-13` and Siftei Da'at `96:20`
- Peleti `96:6`
- Mateh Yehonatan `96:3`
- Arukh HaShulchan `YD 95:15`

Upstream sources fetched through Sefaria MCP:
- Torah: `Numbers 31:23`, `Deuteronomy 7:3`, `Deuteronomy 14:3`
- Mishnah: `Mishnah Avodah Zarah 2:6`
- Talmud: `Chullin 111b:18`, `Avodah Zarah 39a:12`
- Rambam: `Mishneh Torah, Forbidden Foods 9:24`, `17:9`
- `Tur, Yoreh De'ah 96`, `Beit Yosef, Yoreh De'ah 96`, `Shulchan Arukh, Yoreh De'ah 103:6`

No direct HTTP source text or copied external source text was used. `Mishneh Torah, Forbidden Foods 17:27` was fetched during upstream exploration but left out of claims after inspection because it is not a precise support for this seif.

## Legal Claim Table
| Claim id | Source basis | Claim summary | Encoding role |
| --- | --- | --- | --- |
| `claim_yd_96_4_lemon_juice_brought_by_gentiles_permitted` | `YD 96:4` | Lemon juice brought by gentiles is permitted. | direct permission |
| `claim_yd_96_4_salted_fish_pieces_in_barrels_brought_by_gentiles_permitted` | `YD 96:4` | Cut salted-fish pieces brought by gentiles in barrels are permitted. | direct permission |
| `claim_yd_96_4_rema_large_batch_knife_taste_nullification_permits_all` | `YD 96:4` | Rema permits a large batch where initial knife-tainted pieces are nullified and later pieces do not absorb remaining knife taste. | direct Rema batch rule |
| `claim_yd_96_4_rema_lenient_places_eat_cut_cabbage_kompast` | `YD 96:4` | Rema records places with a lenient custom to eat cut cabbage called kompast. | local custom leniency |
| `claim_yd_96_4_rema_strict_places_for_cabbage_must_keep_custom` | `YD 96:4` | Rema records strict places for cut cabbage, and the strict practice should not be changed. | local custom stringency |
| `claim_yd_96_4_rema_non_sharp_apples_dried_turnips_permitted_like_lemons` | `YD 96:4` | Rema permits non-sharp foods such as apples or dried turnips like lemons. | non-sharp boundary |
| `claim_yd_96_4_source_chain_lemon_batch_less_sharp_custom_leniency` | Shakh/Taz/Ba'er Hetev/Kaf HaChayim/Peleti/Arukh HaShulchan | Lemon-like foods are treated as less sharp than radish or chiltit, and batch/custom/special-knife considerations support leniency. | source-chain leniency |
| `claim_yd_96_4_source_chain_strict_lemon_and_sharp_preserve_view` | Gra/Taz/Ba'er Hetev | A stricter branch records lemon-juice and sharp-preserve stringency. | commentary conflict branch |
| `claim_yd_96_4_source_chain_cabbage_after_souring_boundary` | Taz/Be'er HaGolah/Ba'er Hetev/Kaf HaChayim | Cabbage concern applies when cut after souring; cut before souring is a boundary. | cabbage sharpness boundary |
| `claim_yd_96_4_source_chain_non_sharp_not_very_sour_boundary` | Taz/Ba'er Hetev/Peri Megadim/Kaf HaChayim | Rema's final leniency applies to foods not very sour or sharp. | non-sharp commentary boundary |
| `claim_yd_96_4_source_chain_hnn_two_actions_objection_boundary` | Peri Megadim/Peleti/Mateh Yehonatan | The HNN/reabsorption objection is answered by the two-actions and nullification analysis. | batch objection boundary |
| `claim_yd_96_4_source_chain_upstream_gentile_sharp_knife_baseline` | Torah/Mishnah/Talmud/Rambam/Tur/Beit Yosef/YD 103 | Upstream sources establish the gentile/sharp-knife concern narrowed by this seif. | upstream baseline |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_96/smicha86_u04_s96_seif_4.xlog`
- `xlog/scenarios/smicha86/u04/yd_96/seif_4/*.xlog`
- `xlog/evidence/smicha86/u04/yd_96/seif_4/**`

Second-pass changes:
- Added `source_chain` authority/world facts using existing canonical predicates.
- Added six source-chain claims, conditions, supports, and outcomes.
- Added conflict coverage for local cabbage custom variance and lemon batch leniency versus strict sharpness view.
- Added boundary coverage for cabbage cut before souring, not-very-sour/non-sharp foods, HNN/two-actions analysis, and upstream gentile sharp-knife baselines.

## Validation Scenarios
| Scenario | Purpose | Rows | Run evidence |
| --- | --- | --- | --- |
| positive | Direct permissions plus source-chain lemon/batch and HNN-objection outcomes. | 5 | `transcripts/positive.run.txt` |
| negative | A single sharp cut food without batch/custom markers receives no outcome. | 0 | `transcripts/negative.run.txt` |
| boundary | Non-sharp/not-very-sour, before-souring cabbage, and upstream baseline boundaries. | 4 | `transcripts/boundary.run.txt` |
| conflict | Cabbage custom variance and lemon leniency versus strict sharpness branch. | 6 | `transcripts/conflict.run.txt` |
| provenance | All 12 claims and 12 support facts are queryable. | 24 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_96/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_96/seif_4/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u04/yd_96/seif_4/explain/*.json`
- Source-chain selection: `xlog/evidence/smicha86/u04/yd_96/seif_4/linked-source-selection.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_96/seif_4/second-pass-outcomes.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_96/seif_4/evidence-manifest.yaml`
- Direct scenario rows: positive 5, negative 0, boundary 4, conflict 6, provenance 24.
- Source refs: 33. Source claims: 12. Supports: 12. Selected linked sources: 21. Selected upstream sources: 11. Skipped after fetch: 1.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s96_seif_4 --evidence-dir xlog/evidence/smicha86/u04/yd_96/seif_4 --scenario-dir xlog/scenarios/smicha86/u04/yd_96/seif_4 --module-path xlog/programs --memory-mb 16`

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
  slice_id: "smicha86_u04_s96_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
