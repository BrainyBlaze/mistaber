# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u06_s101_seif_5`
- Branch: `encode/smicha86/u06/yd-101/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_5/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the modular XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 101:5` together with the linked commentary source chain.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Used for |
| --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101:5` | `sources/seif-text.json` | Mechaber baseline gizzard and other-innards exclusions |
| `Turei Zahav 101:11` | `sources/linked/turei_zahav_on_shulchan_arukh_yoreh_deah_101_11.json` | Goose-gizzard place/time importance, chicken-gizzard boundary, skinned goose-breast current honor, fatty goose liver |
| `Siftei Kohen 101:14:1` | `sources/linked/siftei_kohen_on_shulchan_arukh_yoreh_deah_101_14_1.json` | Goose-gizzard place/time dependency and Mechaber tension |
| `Ba'er Hetev 101:13` | `sources/linked/baer_hetev_on_shulchan_arukh_yoreh_deah_101_13.json` | Taz summary and local/time dependency |
| `Kaf HaChayim 101:44-47` | `sources/linked/kaf_hachayim_on_shulchan_arukh_yoreh_deah_101_44_1.json` etc. | Goose gizzard, stuffed/empty innards, missing-nikur hindquarter boundaries |
| `Pitchei Teshuva 101:6` | `sources/linked/pitchei_teshuva_on_shulchan_arukh_yoreh_deah_101_6.json` | Pri Chadash leniency and Bechor Shor stringency on skinned goose breast |
| `Peri Megadim, Mishbezot Zahav 101:11:1` | `sources/linked/peri_megadim_on_yoreh_deah_mishbezot_zahav_101_11_1.json` | Major-loss goose-breast boundary, fatty liver, overfat goose requiring rendering |
| `Peri Megadim, Siftei Da'at 101:14:1` | `sources/linked/peri_megadim_on_yoreh_deah_siftei_daat_101_14_1.json` | Current goose-gizzard local importance |

All 12 linked commentary and quoting-commentary refs were fetched through Sefaria MCP; `source-fetch-log.yaml` records 17 total requests and 0 errors.

## Encoding Summary

Changed XLOG files:

- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5_schema.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5_sources.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5_authorities.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5_taxonomy.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_5.xlog`

The second pass preserves the two first-pass Mechaber claims and adds source-chain rules for goose-gizzard local importance, skinned goose-breast authority splits, fatty goose livers, stuffed/empty innards, missing-nikur hindquarters, and overfat geese that require rendering.

Public predicates reused: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `source_dependency`, and `normative_outcome`.

Probabilistic, epistemic, and DILP operators are not used because the fetched sources state deterministic authority and boundary distinctions, not probabilities, modal knowledge claims, or learned-rule induction.

## Validation Scenarios

| Scenario | Purpose | Output rows |
| --- | --- | ---: |
| `positive` | Baseline gizzard/other-innards exclusions plus chicken-gizzard and fatty-liver source-chain outcomes | 4 |
| `negative` | Generic organ and underspecified goose-breast cases produce no YD 101:5 outcome | 0 |
| `boundary` | Place/time, stuffed/empty innards, missing-nikur, and rendering boundaries | 5 |
| `conflict` | Goose-gizzard Mechaber/source-chain tension and skinned goose-breast authority split | 10 |
| `provenance` | 26 claims, 45 support edges, authority holdings, support counts, recursive dependency closure | 139 |

Machine validation: `xlog/evidence/smicha86/u06/yd_101/seif_5/validation-report.md`

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s101_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `approved`
- `changes_requested`
- `domain_escalation_required`
