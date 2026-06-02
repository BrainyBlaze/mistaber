# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_14`
- Branch: `encode/smicha86/u02/yd-105/seif-14`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_14/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:14` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Source-Chain Expansion
- Parsed existing source links: `xlog/evidence/smicha86/u02/yd_105/seif_14/sources/seif-links.json`
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_14/linked-source-selection.yaml`
- Selected linked sources: 12; skipped linked sources: 1
- Selected families include Taz, Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, and Pri Megadim.
- Rambam, Mishnah, Torah, Tur, and Talmud sources remain in scope when directly relevant; for this seif the direct fetched chain provides Tur/Tosafot source markers through Be'er HaGolah and Gra rather than standalone upstream text refs.
- Direct HTTP source retrieval: 0; manual/copied source retrieval: 0
- Source claim refresh: 19 claims and 21 rule-support links in `source-claims.yaml`
- Second-pass outcomes: 3 first-pass claims and 5 first-pass rules covered; uncovered first-pass claims/rules: 0
- Ontology grounding rerun: 17/17 public predicate decisions reused canonical predicates with high confidence.

## What Changed In The Second Pass
- Preserved the first-pass sixty-against-salt permission and made the measurement explicit: sixty is against the whole salt, not an estimated blood quantity.
- Preserved the unwashed-salted-meat branch as sharing the same sixty-against-salt measurement.
- Refined the Rema rationale to derivative blood-absorbed salt only: the salt is not forbidden in itself, so its taste does not extend farther than the blood that caused the prohibition.
- Added boundaries for intrinsically forbidden taste-producing salt and blood-set/maamid salt instead of broadening the derivative-blood-salt permission.
- Kept linked source-chain provenance in `smicha86_u02_s105_seif_14_sources.xlog` so normative runtime scenarios stay bounded.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_14/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_14/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_14/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_14/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_14/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_14/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_14/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_14/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_14/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_14/explain/*.json`

## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 2 | pass |
| negative | 2 | pass |
| boundary | 2 | pass |
| conflict | 6 | pass |
| provenance | 40 | pass |

Validation used real `xlog run` and `xlog explain --format json` scenario execution with `--memory-mb 16`.
Regression scenarios for YD 87:1 through YD 87:11 and YD 105:1 through YD 105:13 passed.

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
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, rationale, exception, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover meaningful positive, negative, boundary, conflict, and provenance cases.
- [ ] Evidence links are complete.

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_14"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `domain_escalation_required`.
