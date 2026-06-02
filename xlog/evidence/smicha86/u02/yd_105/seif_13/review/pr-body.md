# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_13`
- Branch: `encode/smicha86/u02/yd-105/seif-13`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_13/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:13` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Source-Chain Expansion
- Parsed existing source links: `xlog/evidence/smicha86/u02/yd_105/seif_13/sources/seif-links.json`
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_13/linked-source-selection.yaml`
- Selected linked sources: 25; skipped linked sources: 1
- Selected families include Taz, Yad Avraham, Shakh/Siftei Kohen, Shulchan Arukh YD 95, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, and Rabbi Akiva Eiger.
- Rambam, Mishnah, Torah, Tur, and Talmud sources remain in scope when relevant; no such direct upstream ref was selected for this seif's fetched linked chain.
- Direct HTTP source retrieval: 0; manual/copied source retrieval: 0
- Source claim refresh: 34 claims and 35 rule-support links in `source-claims.yaml`
- Second-pass outcomes: 3 first-pass claims and 4 first-pass rules covered; uncovered first-pass claims/rules: 0
- Ontology grounding rerun: 17/17 public predicate decisions reused canonical predicates with high confidence.

## What Changed In The Second Pass
- Preserved and refined the salt/spice-in-meat-bowl permission with clean/no-attached-issur and sharp-spice rationale boundaries.
- Split the dry forbidden-vessel rule into dry non-absorption, lchatchila dry-food permission, clean-vessel presumption, and attached-issur boundary outcomes.
- Added a moist/liquid boundary review outcome from Pitchei Teshuva/Rabbi Akiva Eiger rather than broadening the dry-food permission.
- Kept linked source-chain provenance in `smicha86_u02_s105_seif_13_sources.xlog` so normative runtime scenarios stay bounded.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_13/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_13/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_13/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_13/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_13/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_13/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_13/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_13/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_13/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_13/explain/*.json`

## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 3 | pass |
| negative | 2 | pass |
| boundary | 3 | pass |
| conflict | 6 | pass |
| provenance | 69 | pass |

Validation used real `xlog run` and `xlog explain --format json` scenario execution with `--memory-mb 16`.
Regression scenarios for YD 87:1 through YD 87:11 and YD 105:1 through YD 105:12 passed.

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
  slice_id: "smicha86_u02_s105_seif_13"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `domain_escalation_required`.
