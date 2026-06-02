# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s96_seif_3`
- Branch: `encode/smicha86/u04/yd-96/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_96/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 96:3` after commentary and upstream source-chain expansion.

Approval is semantic approval of the law encoding at the commit listed above; merge still requires final machine validation after approval.

## Second-Pass Source Chain
- Direct linked commentary fetched through Sefaria MCP: Taz 96:10, Shakh 96:18-19, Baer Hetev 96:12-13, Kaf HaChayim YD 96:49-52, Gra 96:12-13, Be'er HaGolah 96:6, Peri Megadim MZ/SD, Kereti 96:9-10, Peleti 96:5, Rabbi Akiva Eiger 96:9, Arukh HaShulchan YD 96:15, and triaged cross-links.
- Upstream sources fetched through Sefaria MCP: Torah meat-milk verses, Mishnah Chullin 8:1, Rambam Forbidden Foods 9:1 and 9:24, Chullin 111b:18, Avodah Zarah 39a:12, Tur YD 96, Beit Yosef YD 96, and Shulchan Arukh YD 103:6.
- Linked-source triage and skipped-source reasons: `xlog/evidence/smicha86/u04/yd_96/seif_3/linked-source-selection.yaml`
- First-pass claim/rule outcomes: `xlog/evidence/smicha86/u04/yd_96/seif_3/second-pass-outcomes.yaml`

## What Changed In The Second Pass
- Preserved the base Mechaber rule for spices pounded in a ben-yomo meat mortar and the Rema stringency for a non-ben-yomo mortar.
- Added the Shakh/Baer Hetev/Kaf HaChayim boundary that salt and other sharp foods are included only when actually pounded, not merely placed in the meat mortar.
- Added source-chain support for Rema's non-ben-yomo stringency from Shakh, Taz, Gra, Peri Megadim, Kereti, Kaf HaChayim, YD 103:6, and Avodah Zarah's chiltit rule.
- Added the Mechaber-leniency explanation from Arukh HaShulchan, Peleti, Rabbi Akiva Eiger, and Gra: heter nat-bar-nat plus non-ben-yomo is treated differently from an issur vessel.
- Added Kaf HaChayim boundaries for cleaned cold-use mortars, uncleaned mortar/salt in dairy, strong salting amounts, and loss or pressing-need leniency.
- Added upstream Torah, Mishnah, Rambam, Talmud, Tur, and Beit Yosef baselines for meat-milk and sharp-food transfer.

## Evidence Files
| Evidence | Path |
| --- | --- |
| Manifest | `xlog/evidence/smicha86/u04/yd_96/seif_3/evidence-manifest.yaml` |
| Source fetch log | `xlog/evidence/smicha86/u04/yd_96/seif_3/source-fetch-log.yaml` |
| Linked-source selection | `xlog/evidence/smicha86/u04/yd_96/seif_3/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u04/yd_96/seif_3/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u04/yd_96/seif_3/second-pass-outcomes.yaml` |
| Grounding ledger | `xlog/evidence/smicha86/u04/yd_96/seif_3/grounding-ledger.yaml` |
| Validation report | `xlog/evidence/smicha86/u04/yd_96/seif_3/validation-report.md` |
| QA run | `xlog/evidence/smicha86/u04/yd_96/seif_3/qa-run.yaml` |

## Validation Scenarios
| Scenario | Purpose | Validation model |
| --- | --- | --- |
| positive | Ben-yomo meat mortar with pounded spices produces the Mechaber restriction and the source-chain pounding-pressure explanation. | XLOG constraints |
| negative | Parve mortar case produces no meat-mortar dairy restriction. | XLOG constraints |
| boundary | Non-ben-yomo, salt, mere-placement, cleaned-cold-mortar, strong-salt/loss, and upstream source-chain boundary cases. | XLOG constraints |
| conflict | Rema non-ben-yomo stringency and the Mechaber leniency basis are visible as a source-chain tension. | XLOG constraints |
| provenance | First-pass and second-pass source claims and rule-support facts are queryable. | XLOG constraints |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` were run for all five checked-in scenarios with `--module-path xlog/programs --memory-mb 16`.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s96_seif_3 --evidence-dir xlog/evidence/smicha86/u04/yd_96/seif_3 --scenario-dir xlog/scenarios/smicha86/u04/yd_96/seif_3 --module-path xlog/programs --memory-mb 16`
- Machine status: `pass`
- Scenario output rows: positive 2, negative 0, boundary 7, conflict 4, provenance 18.
- Source refs: 31. Source claims: 10. Supports: 10. Selected linked sources: 20. Skipped linked sources: 7.
- Human semantic verdict remains pending.

## Reviewer Checklist
- [ ] Selected linked and upstream sources are sufficient.
- [ ] First-pass claims marked preserved, refined, split, rejected, or escalated are classified correctly.
- [ ] New source-chain claims match the fetched commentary/upstream sources.
- [ ] XLOG rules encode the claims without unsupported assumptions.
- [ ] Authority worlds, conflicts, and boundary cases are faithful.
- [ ] Ontology reuse is acceptable.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s96_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
