# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_10`
- Branch: `encode/smicha86/u02/yd-105/seif-10`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_10/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:10` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Source-Chain Expansion
- Parsed existing source links: `xlog/evidence/smicha86/u02/yd_105/seif_10/sources/seif-links.json`
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_10/linked-source-selection.yaml`
- Selected linked sources: 12; skipped linked sources: 5
- Selected families include Yad Avraham, Shakh/Siftei Kohen, Shulchan Arukh YD 70, Kaf HaChayim, Beur HaGra, Be'er HaGolah, and Pri Megadim.
- Direct HTTP source retrieval: 0; manual/copied source retrieval: 0
- Source claim refresh: 17 claims and 19 rule-support links in `source-claims.yaml`
- Second-pass outcomes: 3 first-pass claims and 5 first-pass rules covered; uncovered first-pass claims/rules: 0
- Ontology grounding rerun: 14/14 public predicate decisions reused canonical predicates with high confidence.

## What Changed In The Second Pass
- Preserved both-salted and issur-salted/heter-bland transfer rules.
- Refined heter-salted/issur-bland washing to direct touching cases.
- Split Yad Avraham no-direct-touch emission reaches heter case.
- Added no-contact boundary: heter salted plus issur bland without contact requires no washing.
- Kept Rema some-forbid touching stringency and loss leniency with expanded provenance.
- Source-chain facts are isolated in `smicha86_u02_s105_seif_10_sources.xlog` with one source-chain support rule.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_10/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_10/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_10/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_10/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_10/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_10/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_10/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_10.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_10_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_10/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_10/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_10/explain/*.json`

## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 2 | pass |
| negative | 1 | pass |
| boundary | 4 | pass |
| conflict | 5 | pass |
| provenance | 36 | pass |

Validation used real `xlog run` and `xlog explain --format json` scenario execution with `--memory-mb 16`.
Regression scenarios for YD 87:1 through YD 87:11 and YD 105:1 through YD 105:9 passed.

## Production Gates
- Direct non-MCP source retrieval count: 0
- Selected linked sources missing fetched text or blocker: 0
- First-pass claims/rules without second-pass outcome: 0
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- Rule-to-source and rule-to-provenance coverage: 100%
- Scenario pass rate before human review: 100%
- V1, V1a, V2, V3, V3a, V4, V5, V6, and V7 readiness gates: green

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_10"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `domain_escalation_required`.
