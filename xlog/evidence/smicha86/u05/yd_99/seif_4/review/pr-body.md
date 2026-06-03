## Summary
- Expanded YD 99:4 into 41 linked halakhic/commentary/Talmud refs plus Tur and Beit Yosef upstream, all retrieved through Sefaria MCP.
- Re-encoded the measurement rule with source-chain boundaries for kefah, present-state measurement, pot-wall absorption, fire loss, later-practice rejection of pot-wall estimates, and Peri Megadim's pressing-need exception.
- Added shrinkage/swelling boundaries from Kaf HaChayim and Yad Avraham: unknown fall-time amount, soft melting issur, known initial sixty, later shrinkage, current no-sixty, pot absorption after forbidden state, vapor loss, and swollen-issur spill doubt.

## Evidence
- Source-chain selection: `xlog/evidence/smicha86/u05/yd_99/seif_4/linked-source-selection.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_99/seif_4/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u05/yd_99/seif_4/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_4/validation-report.md`

## Validation
- `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u05_s99_seif_4 --repo-root . --evidence-dir xlog/evidence/smicha86/u05/yd_99/seif_4 --scenario-dir xlog/scenarios/smicha86/u05/yd_99/seif_4 --module-path xlog/programs --memory-mb 16 --command-timeout-seconds 240 --commit second_pass_complete ...`: pass
- `python -m py_compile xlog/tools/run_xlog_slice_validation.py`: pass
- `pytest tests/ontology/test_grounding.py -q`: pass
- `pytest tests/integration -q`: pass
- `git diff --check`: pass
