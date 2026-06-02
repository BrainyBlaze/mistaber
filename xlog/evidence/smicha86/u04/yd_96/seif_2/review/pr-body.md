# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_2`
- Branch: `encode/smicha86/u04/yd-96/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:2` after commentary and upstream source-chain expansion.

Approval is semantic approval of the law encoding at the commit listed above; merge still requires final machine validation after approval.

## Second-Pass Source Chain
- Direct linked commentary fetched through Sefaria MCP: Taz 96:9, Shakh 96:16-17, Baer Hetev 96:10-11, Yad Ephraim 96:1, Kaf HaChayim YD 96:39-48, Gra 96:10-11, Be'er HaGolah 96:5, Pitchei Teshuva 96:3-4, Peri Megadim MZ/SD, Peleti 96:4, Kaf HaChayim OC 447 links, and Arukh HaShulchan YD 114:19.
- Upstream sources fetched through Sefaria MCP: Avodah Zarah 39a:12, Chullin 111b:18, Tur YD 96, Beit Yosef YD 96, Rambam Forbidden Foods 9:1, 9:23, 9:24, Shulchan Arukh YD 103:6, Semag, Issur VeHeter HaArokh 35, Torah meat-milk verses, and Mishnah Chullin 8:1.
- Linked-source triage and skipped-source reasons: `xlog/evidence/smicha86/u04/yd_96/seif_2/linked-source-selection.yaml`
- First-pass claim/rule outcomes: `xlog/evidence/smicha86/u04/yd_96/seif_2/second-pass-outcomes.yaml`

## What Changed In The Second Pass
- Preserved the base rule that garlic, onions, leeks, horseradish, similar sharp foods, sour fruits, and salted fish can follow the radish knife-cut rule.
- Refined onions by maturity and loss boundaries for small unripe onions cut with a non-ben-yomo knife.
- Refined sour foods by intensity: very sour borscht-like foods, sour apples, loss cases, softened mixtures, and local assessment are now explicit boundary material.
- Split salted fish into heavily salted post-salting cuts, slight salt, pre-salting cuts, rinsing/scraping, and nat-bar-nat boundaries.
- Refined Rema's gentile ginger preserve permission: special utensils and plucking remain permissions, but known gentile-knife cutting is a distinct stringency boundary.
- Added dry-sharp and hot/cold knife boundaries from Peri Megadim, Peleti, and Kaf HaChayim.
- Added upstream radish/chiltit baselines from Chullin, Avodah Zarah, Rambam, Tur/Beit Yosef, and related source-chain texts.

## Evidence Files
| Evidence | Path |
| --- | --- |
| Manifest | `xlog/evidence/smicha86/u04/yd_96/seif_2/evidence-manifest.yaml` |
| Source fetch log | `xlog/evidence/smicha86/u04/yd_96/seif_2/source-fetch-log.yaml` |
| Linked-source selection | `xlog/evidence/smicha86/u04/yd_96/seif_2/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u04/yd_96/seif_2/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u04/yd_96/seif_2/second-pass-outcomes.yaml` |
| Grounding ledger | `xlog/evidence/smicha86/u04/yd_96/seif_2/grounding-ledger.yaml` |
| Validation report | `xlog/evidence/smicha86/u04/yd_96/seif_2/validation-report.md` |
| QA run | `xlog/evidence/smicha86/u04/yd_96/seif_2/qa-run.yaml` |

## Validation Scenarios
| Scenario | Purpose | Validation model |
| --- | --- | --- |
| positive | Garlic cut with the relevant meat knife follows the radish knife-cut rule. | XLOG constraints |
| negative | Gentile ginger preserve with special utensils is permitted. | XLOG constraints |
| boundary | Source-chain boundary cases for sour intensity, salted-fish degree/timing, known gentile knives, cold meat knives, and upstream baselines. | XLOG constraints |
| conflict | Rema permissions, sour-fruit intensity, and known-gentile-knife refinements are visible as conflicts or review tensions. | XLOG constraints |
| provenance | First-pass and second-pass source claims and rule-support facts are queryable. | XLOG constraints |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` were run for all five checked-in scenarios with `--module-path xlog/programs --memory-mb 16`.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s96_seif_2 --evidence-dir xlog/evidence/smicha86/u04/yd_96/seif_2 --scenario-dir xlog/scenarios/smicha86/u04/yd_96/seif_2 --module-path xlog/programs --memory-mb 16`
- Machine status: `pass`
- Scenario output rows: positive 1, negative 1, boundary 14, conflict 10, provenance 26.
- Source refs: 22. Source claims: 14. Supports: 14. Selected linked sources: 32. Skipped linked sources: 1.
- Human semantic verdict remains pending.

## Reviewer Checklist
- [ ] Selected linked and upstream sources are sufficient.
- [ ] First-pass claims marked preserved, refined, split, rejected, or escalated are classified correctly.
- [ ] New source-chain claims match the fetched commentary/upstream sources.
- [ ] XLOG rules encode the claims without unsupported assumptions.
- [ ] Authority worlds, exceptions, conflicts, and boundary cases are faithful.
- [ ] Ontology reuse is acceptable.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s96_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
