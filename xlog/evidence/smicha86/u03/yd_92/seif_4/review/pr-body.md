# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_4`
- Branch: `encode/smicha86/u03/yd-92/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_4/evidence-manifest.yaml`

## Summary
- Reworks YD 92:4 after commentary/upstream source-chain expansion.
- Includes Shulchan Arukh/Rema plus selected major commentaries and upstream sources: Taz, Temurah, Yad Avraham, Shakh, Shulchan Arukh YD 98/99, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Chullin, Peri Megadim, Rambam/Mishneh Torah Heave Offerings, Kereti/Peleti, Rabbi Akiva Eiger, Nekudot HaKesef, and Arukh HaShulchan.
- Second-pass re-encoding preserves or refines all first-pass claims/rules and keeps source/provenance facts isolated in `smicha86_u03_s92_seif_4_sources.xlog`.

## Source Chain
- Selected linked refs: 105
- Skipped linked refs: 23
- Source claims: 119
- Supports: 125
- Fetch path: Sefaria MCP only; no direct HTTP and no manual transcription.

## Second Pass
- First-pass claims with explicit outcomes: 9/9
- First-pass rules with explicit outcomes: 14/14
- New public predicates: none
- Canonical predicate reuse: 100%
- Provenance scenario expectations: 119 claims and 125 supports

## Validation
- Validation model: real repo XLOG scenarios only, under `xlog/scenarios/smicha86/u03/yd_92/seif_4`.
- Command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_4 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_4 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_4 --module-path xlog/programs --memory-mb 16`
- Machine validation: pass after `xlog run` and `xlog explain --format json` for all five scenarios.
- Scenario rows: positive 3, negative 2, boundary 21, conflict 5, provenance 350.
- Human semantic validation remains required.

## Evidence Files
- Source selection: `xlog/evidence/smicha86/u03/yd_92/seif_4/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u03/yd_92/seif_4/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u03/yd_92/seif_4/source-claims.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u03/yd_92/seif_4/grounding-ledger.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u03/yd_92/seif_4/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_4/validation-report.md`

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u03_s92_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
