## Summary
- Expanded YD 99:7 into 14 selected linked classical/commentary refs plus 12 selected YD 122/Tur/Beit Yosef/Talmud/parallel source-chain refs, all retrieved through Sefaria MCP.
- Re-encoded the abundant-use vessel rule with the Rashba/Beit Yosef/Gra/Mateh Yehonatan/Arukh HaShulchan defense, Tur/Raah/Taz/Shakh/Ba'er Hetev/Peri Megadim stringency for non-pogem Torah issur, and Kaf HaChayim's practical baseline with ben-yomo caution.
- Refreshed direct, boundary, conflict, negative, and provenance scenarios for source-chain authority worlds, exceptions, and dispute edges.

## Evidence
- Source-chain selection: `xlog/evidence/smicha86/u05/yd_99/seif_7/linked-source-selection.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_99/seif_7/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u05/yd_99/seif_7/second-pass-outcomes.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_99/seif_7/validation-report.md`

## Validation
- `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u05_s99_seif_7 --repo-root . --evidence-dir xlog/evidence/smicha86/u05/yd_99/seif_7 --scenario-dir xlog/scenarios/smicha86/u05/yd_99/seif_7 --module-path xlog/programs --memory-mb 16 --command-timeout-seconds 240 --commit second_pass_complete --regression-evidence xlog/evidence/smicha86/u05/yd_99/seif_7/regression-summary.yaml`: pass
- `python -m py_compile xlog/tools/run_xlog_slice_validation.py`: pass
- `pytest tests/ontology/test_grounding.py -q`: pass
- `pytest tests/integration -q`: pass
- `git diff --check`: pass
