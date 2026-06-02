# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_3`
- Branch: `encode/smicha86/u02/yd-91/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:3` after linked commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires final validation after approval.

## Source-Chain Expansion
- Selected linked sources: 11
- Skipped linked sources: 3
- Selected source families: Shakh/Siftei Kohen, Chullin, Ba'er Hetev, Kaf HaChayim, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, and Kereti.
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_3/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_3/source-fetch-log.yaml`
- Direct HTTP retrieval: 0
- Manual/copied source text: 0
- Selected linked sources missing fetched text or blocker: 0

## Second-Pass Encoding
- Source claims: 18
- XLOG `supports_claim` facts: 21
- First-pass claims with explicit second-pass outcomes: 2/2
- First-pass rules with explicit second-pass outcomes: 4/4
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- New public predicate proposals: none

What changed in the second pass:
- Preserved the meat-bread and cheese-bread pairing restrictions.
- Added the wet-contact condition and dry-contact no-cross-pairing boundary.
- Added bread washing/scraping remediation for hard-surface contact.
- Added stricter handling for soft bread or roast absorption.
- Added raw-meat blood-contact scraping/peeling.
- Isolated source-chain facts in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_3_sources.xlog`.

## Evidence Files
- Source claims: `xlog/evidence/smicha86/u02/yd_91/seif_3/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_3/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_91/seif_3/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_3/validation-report.md`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_3.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_3_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_91/seif_3/*.xlog`

## Machine Validation Evidence
- Runner: `python xlog/tools/run_xlog_slice_validation.py ... --memory-mb 16`
- Scenario rows: positive 3, negative 1, boundary 3, conflict 6, provenance 39
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_3/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_3/explain/*.json`

## Production Gates
- Direct non-MCP source retrieval count: 0
- Selected linked sources missing fetched text or blocker: 0
- First-pass claims/rules without second-pass outcome: 0/0
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- Rule-to-source and rule-to-provenance coverage: 100%
- Scenario pass rate before human review: 100%
- V1, V1a, V2, V3, V3a, V4, V5, V6, and V7 readiness gates: green

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
