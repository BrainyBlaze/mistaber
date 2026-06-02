# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_2`
- Branch: `encode/smicha86/u04/yd-94/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:2` together with the selected seif-linked commentaries and upstream source-chain sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Selected linked refs fetched through Sefaria MCP: 35.
- Added upstream source fetched through Sefaria MCP: `Terumat HaDeshen, Part I 183`.
- Skipped linked refs: 1 modern responsum link with a recorded reason.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2_sources.xlog`.
- Direct `source_ref`, `source_claim`, and `supports_claim` facts live in the source module; the main law module keeps law rules and source-chain outcomes.
- Added five second-pass source-chain claims covering double-sixty chanan rationale, interim-knowledge boundary, single-sixty custom rationale, more-than-two insertions, and removed-food/second-pot edge cases.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u04/yd_94/seif_2/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u04/yd_94/seif_2/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u04/yd_94/seif_2/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u04/yd_94/seif_2/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u04/yd_94/seif_2/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u04/yd_94/seif_2/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u04/yd_94/seif_2/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u04/yd_94/seif_2/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 94:2 claims with explicit second-pass outcome | 3 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain claims added | 5 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source refs queryable in provenance | 37 | source module and provenance transcript |
| Source claims | 8 | source module and provenance scenario |
| Supports | 8 | source module and provenance scenario |

- Source claims: 8.
- Supports: 8.

Every first-pass claim and direct rule support is explicitly marked `refined` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger records canonical reuse for source-chain semantics and zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_2/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Repeated insertion without interim knowledge emits the double-sixty row. | 1 | `transcripts/positive.run.txt` |
| negative | One insertion emits neither repeated-insertion measure outcome. | 0 | `transcripts/negative.run.txt` |
| boundary | Source-chain boundaries emit double-sixty rationale, known-between, single-sixty custom, many-insertions, and removed-food/second-pot rows without collapsing them into the first-pass rules. | 8 | `transcripts/boundary.run.txt` |
| conflict | Records the dispute between double-sixty and the single-sixty/custom positions. | 2 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 53 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Official validator: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_2 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_2 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_2 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_2/validation-report.md`.
- Regression evidence: 44 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_2/regression/`.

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
  slice_id: "smicha86_u04_s94_seif_2"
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
