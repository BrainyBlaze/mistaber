# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_1`
- Branch: `encode/smicha86/u02/yd-91/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:1` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Source-Chain Expansion
- Parsed existing source links: `xlog/evidence/smicha86/u02/yd_91/seif_1/sources/seif-links.json`
- Linked source selection: `xlog/evidence/smicha86/u02/yd_91/seif_1/linked-source-selection.yaml`
- Selected linked sources: 14; skipped linked sources: 5
- Selected families include Tur, Chullin, Rambam/Mishneh Torah, Semag, Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti, and Rabbi Akiva Eiger.
- Skipped links were duplicate Chullin singletons, modern secondary links, and off-seif Ba'er Hetev 91:4.
- Direct HTTP source retrieval: 0; manual/copied source retrieval: 0
- Source claim refresh: 22 claims and 24 rule-support links in `source-claims.yaml`
- Second-pass outcomes: 2 first-pass claims and 4 first-pass rules covered; uncovered first-pass claims/rules: 0
- Ontology grounding rerun: 17/17 public predicate decisions reused canonical predicates with high confidence.

## What Changed In The Second Pass
- Refined actual cold meat-cheese contact to require washing, not kelipah, and to permit after rinsing.
- Refined same-towel wrapping so no actual contact is load-bearing.
- Added dry-contact boundaries: ordinary both-dry contact needs no washing, but salted or sharp dry contact still needs washing.
- Added scrubbing/scraping boundaries for grease, knife pressure, soft foods, and adhesive residue.
- Added Tur-derived lchatchila raw-food and bread-contact boundaries without inventing public predicates.
- Kept linked source-chain provenance in `smicha86_u02_s91_seif_1_sources.xlog` so normative runtime scenarios stay bounded.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_91/seif_1/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_1/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_91/seif_1/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_1/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_91/seif_1/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_1/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_91/seif_1/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_1.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_1_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_91/seif_1/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_1/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_91/seif_1/explain/*.json`

## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 3 | pass |
| negative | 2 | pass |
| boundary | 2 | pass |
| conflict | 6 | pass |
| provenance | 46 | pass |

Validation used real `xlog run` and `xlog explain --format json` scenario execution with `--memory-mb 16`.
Regression scenarios for YD 87:1 through YD 87:11 and YD 105:1 through YD 105:14 passed.

## Production Gates
- Direct non-MCP source retrieval count: 0
- Selected linked sources missing fetched text or blocker: 0
- First-pass claims/rules without second-pass outcome: 0
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- Rule-to-source and rule-to-provenance coverage: 100%
- Scenario pass rate before human review: 100%
- V1, V1a, V2, V3, V3a, V4, V5, V6, and V7 readiness gates: green

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `domain_escalation_required`.
