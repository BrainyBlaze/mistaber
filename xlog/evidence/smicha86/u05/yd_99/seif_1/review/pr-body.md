## Summary
- Expanded YD 99:1 from the direct seif into 48 selected linked sources plus Beit Yosef upstream, all fetched through Sefaria MCP.
- Re-encoded the slice after commentary review: raw/current forbidden bones join heter under Mechaber; pre-cooked, soft/moist, closed-marrow, and preprohibited-pot cases get distinct boundaries; Rema ordinary-loss and significant-loss contexts are separated.
- Added source-chain coverage for Yerushalmi shell/refuse basis, kasherable bone-shell chanan reasoning, Ashkenazi and Sephardi practice, ever-min-hachai dispute, RiV unlike-kind limitation, and Peleti attached-bone scope.

## Evidence
- Source-chain selection: `xlog/evidence/smicha86/u05/yd_99/seif_1/linked-source-selection.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_99/seif_1/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u05/yd_99/seif_1/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_1/validation-report.md`

## Validation
- `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u05_s99_seif_1 --repo-root . --evidence-dir xlog/evidence/smicha86/u05/yd_99/seif_1 --scenario-dir xlog/scenarios/smicha86/u05/yd_99/seif_1 --module-path xlog/programs --memory-mb 16 --command-timeout-seconds 240 --commit second_pass_complete ...`: pass
- `python -m py_compile xlog/tools/run_xlog_slice_validation.py`: pass
- `pytest tests/ontology/test_grounding.py -q`: pass
- `pytest tests/integration -q`: pass
- `git diff --check`: pass
