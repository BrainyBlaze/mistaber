# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_4`
- Branch: `encode/smicha86/u02/yd-91/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:4` after linked commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires final validation after approval.

## Source-Chain Expansion
- Selected linked sources: 65
- Skipped linked sources: 19
- Selected source families: Taz/Turei Zahav, Yad Ephraim, Yad Avraham, Shakh/Siftei Kohen, Pesachim, Shulchan Arukh 105, Rambam/Mishneh Torah, Chullin, Ba'er Hetev, Semag, Nazir, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti/Peleti, Rabbi Akiva Eiger, Arukh HaShulchan, and Nekudot HaKesef.
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_4/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_4/source-fetch-log.yaml`
- Direct HTTP retrieval: 0
- Manual/copied source text: 0
- Selected linked sources missing fetched text or blocker: 0

## Second-Pass Encoding
- Source claims: 80
- XLOG `supports_claim` facts: 88
- First-pass claims with explicit second-pass outcomes: 4/4
- First-pass rules with explicit second-pass outcomes: 8/8
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- New public predicate proposals: none

What changed in the second pass:
- Preserved hot/hot and lower-hot full-prohibition rules.
- Preserved hot-upper/cold-lower kelipah treatment and Rema bedieved peeling leniency.
- Preserved cold/cold rinsing and permission after rinsing.
- Added tataah gavar source grounding and Talmud/Rambam hot-cold ladder.
- Added kli-rishon/kli-sheni heat thresholds and dry/absorbed versus liquid/pot scope caveats.
- Added iruy boundary, kelipah-sixty disputes, unrinsed-cold cooked caveat, and kelipah-measure definition.
- Isolated source-chain facts in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4_sources.xlog`.

## Evidence Files
- Source claims: `xlog/evidence/smicha86/u02/yd_91/seif_4/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_4/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_91/seif_4/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_4/validation-report.md`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_91/seif_4/*.xlog`

## Machine Validation Evidence
- Runner: `python xlog/tools/run_xlog_slice_validation.py ... --memory-mb 16`
- Scenario rows: positive 7, negative 4, boundary 11, conflict 13, provenance 168
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_4/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_4/explain/*.json`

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
  slice_id: "smicha86_u02_s91_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
