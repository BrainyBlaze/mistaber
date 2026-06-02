# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_6`
- Branch: `encode/smicha86/u04/yd-95/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 95:6` after commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## What Changed In The Second Pass
- Re-fetched the seif bundle through Sefaria MCP, including `seif-links.json`.
- Selected 16 direct linked sources for this seif: Taz 95:17, Shakh 95:23-24, Baer Hetev 95:20-21, Kaf HaChayim 95:66-68, Gra 95:26-27, Be'er HaGolah 95:9, Peri Megadim MZ 95:17 and SD 95:23-24, Kereti 95:14, and Ben Ish Hai Beha'alotcha 18.
- Fetched upstream sources through Sefaria MCP: Avodah Zarah 12a, Tosafot on Avodah Zarah 12a, Rosh on Avodah Zarah 1:9, Tur YD 95, Beit Yosef YD 95, Exodus 23:19, Exodus 34:26, Deuteronomy 14:21, Mishnah Chullin 8:1, Mishneh Torah Forbidden Foods 9:1, and Mishneh Torah Forbidden Foods 9:23.
- Refined the Rema lchatchila stringency to uncovered vessels and added covered-vessel lchatchila permission from the commentary chain.
- Added source-chain outcomes for guarded transfer, thick-versus-liquid transfer, Avodah Zarah/Tur/Beit Yosef grounding, and the Torah/Mishnah/Rambam meat-milk baseline.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Used for claim ids |
| --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95:6` | `sources/seif-text.json` | primary three claims |
| `seif-links.json` | `sources/seif-links.json` | link triage |
| Selected direct commentaries | `sources/linked/*.json` | guarded transfer, uncovered boundary, thick/liquid boundary |
| Selected upstream sources | `sources/upstream/*.json` | Avodah Zarah/Tur/Beit Yosef and basar-bechalav baselines |
| Selection log | `linked-source-selection.yaml` | selected/skipped link rationale |
| Fetch log | `source-fetch-log.yaml` | every Sefaria MCP fetch |

## Legal Claim Table
| Claim id | Source chain | Second-pass outcome | Encoding role |
| --- | --- | --- | --- |
| `claim_yd_95_6_mechaber_meat_jug_next_to_milk_jug_in_box_permitted` | SA YD 95:6 plus Taz/Shakh/Kaf rationale | preserved | base permission |
| `claim_yd_95_6_rema_lchatchila_stringency_for_meat_milk_jugs` | SA/Rema plus Shakh/Kaf/PM boundary | refined | uncovered-vessel lchatchila caution |
| `claim_yd_95_6_rema_caution_limited_to_unnecessary_cases` | SA/Rema | preserved | necessary-case boundary |
| `claim_yd_95_6_source_chain_guarded_transfer_rationale` | Taz, Shakh, Baer Hetev, Kaf HaChayim, Peri Megadim | added | guarded meat/milk transfer rationale |
| `claim_yd_95_6_source_chain_uncovered_boundary` | Shakh, Baer Hetev, Kaf HaChayim, PM, Kereti, Ben Ish Hai | added | covered/uncovered boundary |
| `claim_yd_95_6_source_chain_thick_vs_liquid_boundary` | Kaf HaChayim, Kereti, Ben Ish Hai | added | thick visible transfer vs liquid boundary |
| `claim_yd_95_6_source_chain_avodah_zarah_tur_baseline` | Gra, Be'er HaGolah, Avodah Zarah, Tosafot, Rosh, Tur, Beit Yosef | added | upstream source chain |
| `claim_yd_95_6_source_chain_basar_bechalav_upstream_baseline` | Torah, Mishnah Chullin, Rambam | added | meat-milk baseline |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_6.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_6/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_6/**`

The scenario files encode expected behavior with XLOG constraints. The validator records real `xlog run` and `xlog explain --format json` status for each scenario.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Mechaber permission for adjacent meat and milk jugs in a box. | `transcripts/positive.run.txt` |
| negative | Uncovered unnecessary lchatchila placement emits Rema caution plus Mechaber permission. | `transcripts/negative.run.txt` |
| boundary | Necessary use, covered-vessel permission, source-chain rationale, upstream baselines. | `transcripts/boundary.run.txt` |
| conflict | Mechaber/Rema authority distinction plus commentary refinements. | `transcripts/conflict.run.txt` |
| provenance | Primary, linked, and upstream source claims plus supports facts are queryable. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_6/validation-report.md`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u04/yd_95/seif_6/second-pass-outcomes.yaml`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_6/explain/*.json`
- QA run summary: `xlog/evidence/smicha86/u04/yd_95/seif_6/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_6/evidence-manifest.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_6 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_6 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_6 --module-path xlog/programs --memory-mb 16`
- Source refs: 28. Source claims: 8. Supports: 8. Selected linked sources: 16. Skipped linked sources: 2.

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Selected and skipped linked sources are justified in `linked-source-selection.yaml`.
- [ ] Legal claims match the cited source chain.
- [ ] Every first-pass claim/rule has a second-pass outcome.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable and no unnecessary public predicate was added.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
