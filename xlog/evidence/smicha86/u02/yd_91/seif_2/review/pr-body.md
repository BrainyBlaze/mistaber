# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_2`
- Branch: `encode/smicha86/u02/yd-91/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:2` after the linked source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 42
- Skipped linked sources: 8
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_2/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_2/source-fetch-log.yaml`
- Selected refs: Turei Zahav on Shulchan Arukh, Yoreh De'ah 91:1; Turei Zahav on Shulchan Arukh, Yoreh De'ah 91:2; Turei Zahav on Shulchan Arukh, Yoreh De'ah 91:3; Yad Ephraim on Shulchan Arukh, Yoreh De'ah 91:1; Yad Ephraim on Shulchan Arukh, Yoreh De'ah 91:2; Yad Ephraim on Shulchan Arukh, Yoreh De'ah 91:3; Yad Ephraim on Shulchan Arukh, Yoreh De'ah 91:4; Yad Avraham on Shulchan Arukh, Yoreh Deah 91:1; Siftei Kohen on Shulchan Arukh, Yoreh De'ah 91:2:1; Siftei Kohen on Shulchan Arukh, Yoreh De'ah 91:3:1; Chullin 107b:15-16; Ba'er Hetev on Shulchan Arukh, Yoreh De'ah 91:2; Ba'er Hetev on Shulchan Arukh, Yoreh De'ah 91:3; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:4:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:5:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:6:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:7:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:8:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:9:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:10:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:11:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:12:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:13:1; Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 91:14:1; Beur HaGra on Shulchan Arukh, Yoreh De'ah 91:1; Beur HaGra on Shulchan Arukh, Yoreh De'ah 91:2; Beur HaGra on Shulchan Arukh, Yoreh De'ah 91:3; Be'er HaGolah on Shulchan Arukh, Yoreh De'ah 91:2; Pitchei Teshuva on Shulchan Arukh, Yoreh De'ah 91:2; Pitchei Teshuva on Shulchan Arukh, Yoreh De'ah 91:3; Peri Megadim on Yoreh De'ah, Mishbezot Zahav 91:1:1-2; Peri Megadim on Yoreh De'ah, Mishbezot Zahav 91:2:1; Peri Megadim on Yoreh De'ah, Mishbezot Zahav 91:3:1; Peri Megadim on Yoreh De'ah, Siftei Da'at 91:2:1; Peri Megadim on Yoreh De'ah, Siftei Da'at 91:3:1; Kereti on Shulchan Arukh, Yoreh De'ah 91:2; Peleti on Shulchan Arukh, Yoreh De'ah 91:1; Rabbi Akiva Eiger on Shulchan Arukh, Yoreh De'ah 91:2; Rabbi Akiva Eiger on Shulchan Arukh, Yoreh De'ah 91:3; Rabbi Akiva Eiger on Shulchan Arukh, Yoreh De'ah 91:4; Ben Ish Hai, Halachot 2nd Year, Metzora 9:1; Nekudot HaKesef on Shulchan Arukh, Yoreh De'ah 91:2

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_2_lchatchila_forbidden_food_requiring_washing` | rule | One may not initially place a food that would require rinsing, such as cold permitted meat in a cold forbidden bowl, because it might be eaten without rinsing. |
| `claim_yd_91_2_regularly_rinsed_food_permitted_lchatchila` | boundary | Foods that are normally rinsed, such as raw meat, may initially be placed in the cold forbidden vessel case. |
| `claim_yd_91_2_rema_dry_food_cold_absorbed_vessel_no_rinsing` | exception | Rema limits the rinsing concern to slightly moist foods; a completely dry food may be placed in a vessel that absorbed only cold prohibition without any rinsing. |
| `claim_yd_91_2_talmud_washing_no_kelipah_origin` | upstream_source | The upstream Talmudic source frames cold contact as requiring washing but not kelipah. |
| `claim_yd_91_2_clear_issur_risk_lchatchila_restriction` | rationale | The lchatchila restriction applies where a clear issur or forbidden-vessel problem is present and the later remedy may be forgotten. |
| `claim_yd_91_2_issur_in_heter_vessel_same_rinsing_concern` | extension | The same lchatchila concern applies when cold issur is placed in a cold heter vessel and the relevant item is not normally rinsed. |
| `claim_yd_91_2_washed_metal_vessel_cold_use_permitted` | boundary | If a metal or regular washable forbidden vessel was washed well first, cold permitted food may be placed in it and the food does not require later washing. |
| `claim_yd_91_2_wiped_unwashed_vessel_still_needs_washing` | boundary | A vessel that was merely wiped but not washed remains a disputed or stricter case; lchatchila use is restricted and the food requires washing if used. |
| `claim_yd_91_2_clay_hot_absorbed_vessel_cold_use_restricted` | exception | Earthenware or no-remedy vessels that absorbed hot issur are restricted even for cold use, because washing does not remove the longer-term concern. |
| `claim_yd_91_2_impossible_to_rinse_liquid_forbidden` | exception | Liquids or brine that cannot be rinsed are a stricter case when placed in a forbidden vessel, because the ordinary washing remedy cannot be applied. |
| `claim_yd_91_2_pressing_need_guest_bediavad` | bediavad_boundary | In a pressing-need or guest-at-a-non-Jewish-home case, some authorities treat the case like bediavad, while still requiring washing the vessel first where possible. |
| `claim_yd_91_2_grease_pressure_requires_scrubbing` | scrubbing_boundary | Grease, pressure, congealed fat, or similar adhesion cases require scrubbing or stronger removal, not ordinary rinsing alone. |
| `claim_yd_91_2_raw_roast_washing_custom_boundary` | custom_boundary | Raw meat is treated as normally washed when it will be cooked; for roasting, the boundary depends on whether the relevant practice requires pre-roast washing. |
| `claim_yd_91_2_dry_cold_absorbed_vessel_no_rinsing_refined` | refinement | The Rema dry-food permission is refined by commentaries distinguishing dry food, cold-only absorption, washing the vessel first, and disputed hot-absorbed vessel cases. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_2.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_2_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_2/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_2/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Moist cooked food in a cold forbidden vessel remains prohibited lchatchila and requires washing. | `transcripts/positive.run.txt` |
| negative | Dry cold-absorbed vessel case receives Rema/no-rinsing treatment. | `transcripts/negative.run.txt` |
| boundary | Normally washed raw meat and the roasting custom boundary are represented. | `transcripts/boundary.run.txt` |
| conflict | Washed-vessel, clay-vessel, liquid/brine, pressing-need, and scrubbing boundaries are queryable. | `transcripts/conflict.run.txt` |
| provenance | Selected source-chain claims and support facts are queryable from the source module. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_2/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_2"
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
