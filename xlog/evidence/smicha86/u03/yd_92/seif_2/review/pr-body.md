# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_2`
- Branch: `encode/smicha86/u03/yd-92/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_2/evidence-manifest.yaml`

## Summary
- Reworks YD 92:2 after commentary/upstream source-chain expansion.
- Includes Shulchan Arukh/Rema plus selected major commentaries and upstream sources: Taz, Yad Avraham, Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Chullin, Rambam, Semag, Pri Megadim, Kereti/Peleti, Rabbi Akiva Eiger, Mateh Yehonatan, and Nekudot HaKesef.
- Second-pass re-encoding preserves or refines all first-pass claims/rules and keeps source/provenance facts isolated in `smicha86_u03_s92_seif_2_sources.xlog`.

## Source Chain
- Selected linked refs: 80
- Skipped linked refs: 9
- Source claims: 94
- Supports: 99
- Fetch path: Sefaria MCP only; no direct HTTP and no manual transcription.

## Second Pass
- First-pass claims with explicit outcomes: 8/8
- First-pass rules with explicit outcomes: 13/13
- New public predicates: none
- Canonical predicate reuse: 100%
- Provenance scenario expectations: 94 claims and 99 supports

## Validation
- Validation model: real repo XLOG scenarios only, under `xlog/scenarios/smicha86/u03/yd_92/seif_2`.
- Command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_2 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_2 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_2 --module-path xlog/programs --memory-mb 16`
- Machine validation: pass after `xlog run` and `xlog explain --format json` for all five scenarios.
- Scenario rows: positive 1, negative 2, boundary 9, conflict 5, provenance 189.
- Human semantic validation remains required.

## Evidence Files
- Source selection: `xlog/evidence/smicha86/u03/yd_92/seif_2/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u03/yd_92/seif_2/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u03/yd_92/seif_2/source-claims.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u03/yd_92/seif_2/grounding-ledger.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u03/yd_92/seif_2/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_2/validation-report.md`

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u03_s92_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
