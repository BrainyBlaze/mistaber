## Summary
- Expanded YD 99:2 from the direct seif into 12 selected linked sources plus Tur and Beit Yosef upstream, all fetched through Sefaria MCP.
- Re-encoded the raw/cooked-alone bone distinction after commentary review: cooked-alone bones join issur because absorbed meat may have diminished into the bones; raw/current bones still join heter.
- Added source-chain boundaries for known original meat amount, Ashkenazi chanan practice, cooking with other issur pieces, salting analogs, Yad Avraham absorbed-bone/salt-scope views, and Gra pot-absorption basis.

## Evidence
- Source-chain selection: `xlog/evidence/smicha86/u05/yd_99/seif_2/linked-source-selection.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_99/seif_2/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u05/yd_99/seif_2/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_2/validation-report.md`

## Validation
- `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u05_s99_seif_2 --repo-root . --evidence-dir xlog/evidence/smicha86/u05/yd_99/seif_2 --scenario-dir xlog/scenarios/smicha86/u05/yd_99/seif_2 --module-path xlog/programs --memory-mb 16 --command-timeout-seconds 240 --commit second_pass_complete ...`: pass
- `python -m py_compile xlog/tools/run_xlog_slice_validation.py`: pass
- `pytest tests/ontology/test_grounding.py -q`: pass
- `pytest tests/integration -q`: pass
- `git diff --check`: pass
