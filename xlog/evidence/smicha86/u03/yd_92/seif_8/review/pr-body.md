# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_8`
- Branch: `encode/smicha86/u03/yd-92/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:8` together with the selected seif-linked commentaries and upstream source-chain sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Parsed `sources/seif-links.json`: 31 linked refs.
- Selected linked refs fetched through Sefaria MCP: 26.
- Added upstream Rambam source fetched through Sefaria MCP: `Mishneh Torah, Defilement of Foods 7:4`, cited by Pitchei Teshuva for the food/melted-fat boundary.
- Skipped linked refs: 5, each with an explicit skip reason in `linked-source-selection.yaml`.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_8_sources.xlog`.
- Moved direct `source_ref`, `source_claim`, and `supports_claim` facts out of the main law module and into the source module.
- Added five second-pass source-chain claims covering liquid-steam status, lower-pan content/measure, yad-soledet and hot-upper-pot boundaries, covered/touching/clean-surface boundaries, and drying-meat washing concerns.
- Source claims: 38.
- Supports: 41.
- Source-chain artifact coverage claims: 27.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u03/yd_92/seif_8/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u03/yd_92/seif_8/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u03/yd_92/seif_8/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u03/yd_92/seif_8/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u03/yd_92/seif_8/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u03/yd_92/seif_8/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u03/yd_92/seif_8/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u03/yd_92/seif_8/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 92:8 claims preserved/refined | 6 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain semantic claims added | 5 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source-chain artifact coverage claims | 27 | `source-claims.yaml`, source module, provenance scenario |
| Rule-to-claim support facts | 41 | source module and provenance scenario |
| Source refs queryable in provenance | 28 | source module and provenance transcript |

Every first-pass claim and rule is marked `preserved` or `refined` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger reruns canonical reuse for the added source-chain semantics and records zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_8.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_8_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_8/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_8/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Uncovered direct yad-soledet dairy steam forbids and requires sixty. | 3 | `transcripts/positive.run.txt` |
| negative | Cool steam and meat-drying custom are permitted and reject the forbidden outcome. | 2 | `transcripts/negative.run.txt` |
| boundary | Covered-pan, lechatchila, and source-chain commentary boundaries. | 8 | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | 0 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 107 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_8 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_8 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_8 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_8/validation-report.md`.
- Regression evidence: 40 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_8/regression/`.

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
  slice_id: "smicha86_u03_s92_seif_8"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
