# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s93_seif_1`
- Branch: `encode/smicha86/u03/yd-93/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_93/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 93:1` together with the selected seif-linked commentaries and upstream source-chain sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Parsed `sources/seif-links.json`: 92 linked refs.
- Selected linked refs fetched through Sefaria MCP: 90.
- Added upstream sources fetched through Sefaria MCP: `Zevachim 96b:13`, `Chullin 97a:4`, `Mishneh Torah, Forbidden Foods 9:11`, `Teshuvot HaRivash 126`, and `Sefer Mitzvot Gadol, Negative Commandments 131`.
- Skipped linked refs: 2 cross-siman quoting links with recorded reasons.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1_sources.xlog`.
- Direct `source_ref`, `source_claim`, and `supports_claim` facts live in the source module; the main law module keeps law rules and source-chain outcomes.
- Added five second-pass source-chain claims covering absorbed taste/measure, non-ben-yomo reuse, lid cleanability custom, steam heat-threshold, and hot-lid/cold-pot kelipah boundaries.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u03/yd_93/seif_1/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u03/yd_93/seif_1/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u03/yd_93/seif_1/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u03/yd_93/seif_1/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u03/yd_93/seif_1/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u03/yd_93/seif_1/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u03/yd_93/seif_1/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u03/yd_93/seif_1/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 93:1 claims with explicit second-pass outcome | 13 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain claims added | 5 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source refs queryable in provenance | 91 | source module and provenance transcript |
| Source claims | 18 | source module and provenance scenario |
| Supports | 20 | source module and provenance scenario |

- Source claims: 18.
- Supports: 20.

Every first-pass claim and direct rule support is explicitly marked `refined` or `preserved` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger records canonical reuse for source-chain semantics and zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_93/smicha86_u03_s93_seif_1_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_93/seif_1/*.xlog`
- `xlog/evidence/smicha86/u03/yd_93/seif_1/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Within-24-hours meat-pot/dairy cooking prohibition and whole-pot measure. | 3 | `transcripts/positive.run.txt` |
| negative | Non-ben-yomo food permission with pot restriction and other-food permission. | 4 | `transcripts/negative.run.txt` |
| boundary | Lid equivalence, custom stringency, need/loss leniency, hot/cold transfer, kelipah, empty-pot, and source-chain boundaries. | 16 | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 129 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Official validator: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s93_seif_1 --evidence-dir xlog/evidence/smicha86/u03/yd_93/seif_1 --scenario-dir xlog/scenarios/smicha86/u03/yd_93/seif_1 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u03/yd_93/seif_1/validation-report.md`.
- Regression evidence: 42 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_93/seif_1/regression/`.

## Reviewer Checklist
- [ ] Selected source-chain refs are sufficient and came through Sefaria MCP.
- [ ] Direct and source-chain claims match the cited source artifacts.
- [ ] Second-pass refined outcomes are acceptable.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority worlds, source-chain review world, and boundary cases are faithful.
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
- approved
- changes_requested
- rejected
- domain_escalation_required
