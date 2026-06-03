## Summary
- Expanded YD 100:3 beyond the first-pass lost-beriah soup-pot rule into fetched linked-source semantics.
- Added executable boundaries for filtering, poured-and-checked portions, large versus tiny beriah after filtering, whole/unrecognized scope, and flea/pagum not-filterable cases.
- Selected 10 Sefaria-fetched source-chain refs; skipped 1 modern summary ref.

## Validation
- `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u05_s100_seif_3 --repo-root . --evidence-dir xlog/evidence/smicha86/u05/yd_100/seif_3 --scenario-dir xlog/scenarios/smicha86/u05/yd_100/seif_3 --module-path xlog/programs --memory-mb 16 --command-timeout-seconds 240 --commit second_pass_complete --regression-evidence xlog/evidence/smicha86/u05/yd_100/seif_3/regression-summary.yaml`

## Review Status
- Machine gates pass after second-pass source-chain re-encoding.
- Human semantic validation remains required.
