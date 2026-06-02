# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_7`
- Branch: `encode/smicha86/u03/yd-92/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:7` together with the selected seif-linked commentaries and close upstream/cross-reference sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Parsed `sources/seif-links.json`: 95 linked refs.
- Selected linked refs fetched through Sefaria MCP: 89.
- Skipped linked refs: 6, each with an explicit skip reason in `linked-source-selection.yaml`.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_7_sources.xlog`.
- Moved direct `source_ref`, `source_claim`, and `supports_claim` facts out of the main law module and into the source module.
- Added six second-pass source-chain claims covering pressing-need scope, urgent-pour boundary, floor-spill fire/heat boundary, stream continuity/kelipah boundary, hot receiving-pot lower-prevails scope, and lid boiling/steam boundary.
- Source claims: 102.
- Supports: 108.
- Source-chain artifact coverage claims: 89.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u03/yd_92/seif_7/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u03/yd_92/seif_7/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u03/yd_92/seif_7/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u03/yd_92/seif_7/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u03/yd_92/seif_7/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u03/yd_92/seif_7/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u03/yd_92/seif_7/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u03/yd_92/seif_7/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 92:7 claims preserved/refined | 7 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain semantic claims added | 6 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source-chain artifact coverage claims | 89 | `source-claims.yaml`, source module, provenance scenario |
| Rule-to-claim support facts | 108 | source module and provenance scenario |
| Source refs queryable in provenance | 90 | source module and provenance transcript |

Every first-pass claim and rule is marked `preserved` or `refined` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger reruns canonical reuse for the added source-chain semantics and records zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_7.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_7_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_7/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_7/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Pressing-need leniency with sixty and Rema custom acceptance. | 2 | `transcripts/positive.run.txt` |
| negative | Floor-spill second-vessel treatment, pot forbidden, food permitted, and no all-forbidden hot-first-vessel outcome. | 3 | `transcripts/negative.run.txt` |
| boundary | Stream, hot first-vessel, lid-drop, and source-chain commentary boundaries. | 12 | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 300 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_7 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_7 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_7 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_7/validation-report.md`.
- Regression evidence: 39 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_7/regression/`.

## Reviewer Checklist
- [ ] Selected source-chain refs are sufficient and came through Sefaria MCP.
- [ ] Direct and source-chain claims match the cited source artifacts.
- [ ] Second-pass preserved/refined outcomes are acceptable.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority worlds, source-chain review world, and boundary cases are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u03_s92_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
