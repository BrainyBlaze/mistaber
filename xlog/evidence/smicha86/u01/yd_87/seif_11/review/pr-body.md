## Mistaber XLOG slice: YD 87:11

Second-pass commentary/upstream source-chain expansion is complete for this existing slice PR.

### What changed in the second pass
- Selected major linked sources from `seif-links.json` instead of fetching every link indiscriminately.
- Fetched selected source texts through Sefaria MCP only; direct HTTP/manual transcription count remains `0`.
- Added Taz, Shakh, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Bavli Chullin, Rambam, Smag, Peri Megadim, Kereti, Peleti, R. Akiva Eiger, Mateh Yehonatan, Arukh HaShulchan, and cross-siman Kaf HaChayim source-chain claims.
- Re-encoded the slice with separate kosher-stomach-skin taste, sixty-proxy, forbidden stomach-skin, intrinsic forbidden maamid, mixed coagulant, zeh v'zeh gorem, dissent, stomach-content versus stomach-skin, and cross-siman cheese-setting boundaries.
- Refreshed scenarios for permissive outcomes, prohibitions, boundary cases, conflicts, and provenance.

### Evidence
- Linked source selection: `xlog/evidence/smicha86/u01/yd_87/seif_11/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u01/yd_87/seif_11/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u01/yd_87/seif_11/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u01/yd_87/seif_11/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u01/yd_87/seif_11/grounding-ledger.yaml`
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_11/evidence-manifest.yaml`
- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_11/validation-report.md`

### Machine status
- Slice scenarios: pass (`qa-run.yaml`, five scenario run/explain pairs)
- Regression scenarios for prior seifim: pass (`regression/seif_1` through `regression/seif_10`)
- Human review: ready for `awaiting-human`; `source-chain-expansion-required` can be removed after this commit is pushed
