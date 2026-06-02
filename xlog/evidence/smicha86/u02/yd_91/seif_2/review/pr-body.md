# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_2`
- Branch: `encode/smicha86/u02/yd-91/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:2` after linked commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires final validation after approval.

## Source-Chain Expansion
- Selected linked sources: 42
- Skipped linked sources: 8
- Selected source families: Taz/Turei Zahav, Yad Ephraim, Yad Avraham, Shakh/Siftei Kohen, Chullin, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti/Peleti, Rabbi Akiva Eiger, Ben Ish Hai, and Nekudot HaKesef.
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_2/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_2/source-fetch-log.yaml`
- Direct HTTP retrieval: 0
- Manual/copied source text: 0
- Selected linked sources missing fetched text or blocker: 0

## Second-Pass Encoding
- Source claims: 56
- XLOG `supports_claim` facts: 58
- First-pass claims with explicit second-pass outcomes: 3/3
- First-pass rules with explicit second-pass outcomes: 5/5
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- New public predicate proposals: none

What changed in the second pass:
- Preserved the base moist-food lchatchila restriction, regular-washing boundary, and Rema dry-food/no-rinsing boundary.
- Added clear-issur rationale and the inverse case of issur in a heter vessel.
- Added washed metal vessel permission, wiped-but-unwashed vessel boundary, and clay/hot-absorbed vessel restriction.
- Added impossible-to-rinse liquid/brine restriction, pressing-need guest bediavad treatment, grease/pressure scrubbing, raw-meat/roasting custom, and dry-cold-absorbed-vessel refinements.
- Isolated source-chain facts in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_2_sources.xlog`.

## Evidence Files
- Source claims: `xlog/evidence/smicha86/u02/yd_91/seif_2/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_2/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_91/seif_2/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_2/validation-report.md`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_2.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_2_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_91/seif_2/*.xlog`

## Machine Validation Evidence
- Runner: `python xlog/tools/run_xlog_slice_validation.py ... --memory-mb 16`
- Scenario rows: positive 3, negative 3, boundary 2, conflict 12, provenance 114
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_2/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_2/explain/*.json`
- Regression evidence: YD 87:1-11, YD 105:1-14, and YD 91:1 evidence files referenced in the manifest.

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
  slice_id: "smicha86_u02_s91_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
