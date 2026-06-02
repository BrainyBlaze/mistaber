# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_1`
- Branch: `encode/smicha86/u04/yd-94/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the expanded second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:1` together with the selected seif-linked commentaries and upstream source-chain sources.
All source text used for claims was fetched through Sefaria MCP; direct HTTP and manual transcription remain disabled.

## Source-Chain Expansion
- Selected linked refs fetched through Sefaria MCP: 58.
- Added upstream source fetched through Sefaria MCP: `Zevachim 96b:13`.
- Skipped linked refs: 4 quoting or modern practical-summary links with recorded reasons.
- Added source module: `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1_sources.xlog`.
- Direct `source_ref`, `source_claim`, and `supports_claim` facts live in the source module; the main law module keeps law rules and source-chain outcomes.
- Added five second-pass source-chain claims covering inserted-part extent, ben-yomo first-utensil use, metal heat-transfer dispute, first-opinion custom, and known-absorption taste/sixty measurement.

## Evidence Files
| Artifact | Path |
| --- | --- |
| Source fetch log | `xlog/evidence/smicha86/u04/yd_94/seif_1/source-fetch-log.yaml` |
| Linked source selection | `xlog/evidence/smicha86/u04/yd_94/seif_1/linked-source-selection.yaml` |
| Source claims | `xlog/evidence/smicha86/u04/yd_94/seif_1/source-claims.yaml` |
| Second-pass outcomes | `xlog/evidence/smicha86/u04/yd_94/seif_1/second-pass-outcomes.yaml` |
| Ontology grounding ledger | `xlog/evidence/smicha86/u04/yd_94/seif_1/grounding-ledger.yaml` |
| QA set | `xlog/evidence/smicha86/u04/yd_94/seif_1/qa-set.yaml` |
| QA run | `xlog/evidence/smicha86/u04/yd_94/seif_1/qa-run.yaml` |
| Validation report | `xlog/evidence/smicha86/u04/yd_94/seif_1/validation-report.md` |

## Second-Pass Claim Summary
| Claim group | Count | Evidence |
| --- | ---: | --- |
| Direct YD 94:1 claims with explicit second-pass outcome | 4 | `source-claims.yaml`, `second-pass-outcomes.yaml` |
| Source-chain claims added | 5 | `source-claims.yaml`, `linked-source-selection.yaml` |
| Source refs queryable in provenance | 60 | source module and provenance transcript |
| Source claims | 9 | source module and provenance scenario |
| Supports | 11 | source module and provenance scenario |

- Source claims: 9.
- Supports: 11.

Every first-pass claim and direct rule support is explicitly marked `refined` in `second-pass-outcomes.yaml`; none are silently reused.
No new public predicates were introduced. The grounding ledger records canonical reuse for source-chain semantics and zero public predicate proposals.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_1/**`

The scenario files encode expected behavior with XLOG constraints; no transcript/string-substring oracle is used in place of real scenario constraints.

## Validation Scenarios
| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Ben-yomo spoon insertion emits inserted-part measure and ben-yomo condition rows. | 2 | `transcripts/positive.run.txt` |
| negative | Not-ben-yomo insertion emits no inserted-part or whole-spoon measure rows. | 0 | `transcripts/negative.run.txt` |
| boundary | Metal-spoon yesh-omrim view, Rema custom preference, and five source-chain boundaries are represented without a whole-spoon custom row. | 12 | `transcripts/boundary.run.txt` |
| conflict | Records the authority dispute between the whole-metal-spoon view and the custom-followed first opinion. | 2 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and support facts are queryable from the source module. | 80 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` and `xlog explain --format json` exited 0 for all five slice scenarios.
- Official validator: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_1 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_1 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_1 --module-path xlog/programs --memory-mb 16`.
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_1/validation-report.md`.
- Regression evidence: 43 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_1/regression/`.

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
  slice_id: "smicha86_u04_s94_seif_1"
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
