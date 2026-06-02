# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_11`
- Branch: `encode/smicha86/u02/yd-105/seif-11`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_11/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:11` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Source-Chain Expansion
- Parsed existing source links: `xlog/evidence/smicha86/u02/yd_105/seif_11/sources/seif-links.json`
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_11/linked-source-selection.yaml`
- Selected linked sources: 15; skipped linked sources: 6
- Selected families include Taz, Yad Avraham, Shakh/Siftei Kohen, Shulchan Arukh YD 91:6, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, and Pri Megadim.
- Direct HTTP source retrieval: 0; manual/copied source retrieval: 0
- Source claim refresh: 20 claims and 23 rule-support links in `source-claims.yaml`
- Second-pass outcomes: 3 first-pass claims and 6 first-pass rules covered; uncovered first-pass claims/rules: 0
- Ontology grounding rerun: 14/14 public predicate decisions reused canonical predicates with high confidence.

## What Changed In The Second Pass
- Preserved lower fatty issur, upper kelipah, and Rema no-position custom branches.
- Refined the Rema no-position branch with a lean upper-issur kelipah exception.
- Added Kaf HaChayim's doubtful-tereifah significant-loss/mitzvah leniency, permitting reliance on kelipah with added leniency factors.
- Kept the upstream YD 91:6 fatty-transfer cross-reference in the source chain.
- Source-chain facts are isolated in `smicha86_u02_s105_seif_11_sources.xlog` with one source-chain support rule.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_11/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_11/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_11/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_11/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_11/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_11/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_11/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_11.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_11_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_11/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_11/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_11/explain/*.json`

## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 6 | pass |
| negative | 4 | pass |
| boundary | 8 | pass |
| conflict | 6 | pass |
| provenance | 43 | pass |

Validation used real `xlog run` and `xlog explain --format json` scenario execution with `--memory-mb 16`.
Regression scenarios for YD 87:1 through YD 87:11 and YD 105:1 through YD 105:10 passed.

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
  slice_id: "smicha86_u02_s105_seif_11"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `domain_escalation_required`.
