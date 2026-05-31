## Mistaber XLOG slice: YD 87:5

Second-pass commentary/upstream source-chain expansion is complete for this existing slice PR.

### What changed in the second pass
- Selected major linked sources from `seif-links.json` instead of fetching every link indiscriminately.
- Fetched selected source texts through Sefaria MCP only; direct HTTP/manual transcription count remains `0`.
- Added Bavli Beitzah, Yerushalmi Beitzah, Rambam, Taz, Shach, Gra, Be'er HaGolah, Pitchei Teshuva, and Kaf HaChayim source-chain claims.
- Deselected `Sefer Mitzvot Gadol, Negative Commandments 132` after MCP fetch/content inspection because it did not support the egg/meat-milk chain for this slice.
- Re-encoded XLOG with commentary worlds for Shach/Kaf/Taz and upstream worlds for Bavli/Yerushalmi/Rambam.
- Refreshed scenarios for soft-shell, attached-by-sinews, natural-laying, after-the-fact, custom, and milk-after-yolk conflicts.

### Evidence
- Linked source selection: `xlog/evidence/smicha86/u01/yd_87/seif_5/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u01/yd_87/seif_5/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u01/yd_87/seif_5/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u01/yd_87/seif_5/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u01/yd_87/seif_5/grounding-ledger.yaml`
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_5/evidence-manifest.yaml`
- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_5/validation-report.md`

### Machine status
- Slice scenarios: pass
- Regression scenarios for prior seifim: pass (`seif_1` through `seif_4`)
- Human review: ready after second-pass expansion
