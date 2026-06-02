# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_9`
- Branch: `encode/smicha86/u03/yd-92/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_9/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:9` together with the selected seif-linked commentaries and upstream source-chain sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Parsed `sources/seif-links.json`: 28 linked refs.
- Selected linked refs fetched through Sefaria MCP: 28.
- Added upstream sources fetched through Sefaria MCP: `Terumat HaDeshen, Part I 176`, `Pesachim 76a`, `Mishneh Torah, Forbidden Foods 17:3`, `Mishneh Torah, Forbidden Foods 17:7`, and `Numbers 31:23`.
- Skipped linked refs: 0.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_9_sources.xlog`.
- Moved direct `source_ref`, `source_claim`, and `supports_claim` facts out of the main law module and into the source module.
- Added five second-pass source-chain claims covering heat-source, interrupted-drip/irui, single-drop/lower-prevails, material remediation, and stale-tallow practical boundaries.
- Source claims: 40.
- Supports: 40.
- Source-chain artifact coverage claims: 33.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u03/yd_92/seif_9/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u03/yd_92/seif_9/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u03/yd_92/seif_9/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u03/yd_92/seif_9/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u03/yd_92/seif_9/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u03/yd_92/seif_9/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u03/yd_92/seif_9/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u03/yd_92/seif_9/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 92:9 claims refined | 2 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain semantic claims added | 5 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source-chain artifact coverage claims | 33 | `source-claims.yaml`, source module, provenance scenario |
| Rule-to-claim support facts | 40 | source module and provenance scenario |
| Source refs queryable in provenance | 34 | source module and provenance transcript |

Every first-pass claim and rule is marked `refined` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger reruns canonical reuse for the added source-chain semantics and records zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_9.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_9_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_9/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_9/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Tallow candle made like wax candle drips on a vessel and requires scraping only. | 1 | `transcripts/positive.run.txt` |
| negative | Hot molten tallow on a vessel requires hagalah and rejects the scraping-only outcome. | 1 | `transcripts/negative.run.txt` |
| boundary | Direct and source-chain tallow-candle boundaries. | 7 | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 114 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_9 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_9 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_9 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_9/validation-report.md`.
- Regression evidence: 41 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_9/regression/`.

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
  slice_id: "smicha86_u03_s92_seif_9"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
