## Summary
- Expands YD 91:8 beyond the Shulchan Arukh text into selected major commentaries and upstream sources.
- Adds source-chain coverage for Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Peri Megadim, Rabbi Akiva Eiger, Torah verses, Mishnah Chullin, Rambam, YD 87:1, and YD 105:1.
- Keeps source/provenance facts isolated in `smicha86_u02_s91_seif_8_sources.xlog`; normative rules remain in the main seif module.

## Source Chain
- Selected linked refs: 9
- Skipped linked refs: 3
- Extra upstream refs: 7
- Source claims: 26
- Supports: 30

## Semantic Delta
- Actual cooking remains the Torah-level meat-in-milk baseline with benefit forbidden.
- Salting/pickling in YD 91:8 is eating-forbidden but benefit-permitted.
- Doubtful pickling is lenient for meat and milk.
- Removed-from-fire milk is benefit-permitted only if the meat is not visibly changed by heat.
- The benefit permission is post-facto and does not permit intentional lchatchilah salting/pickling; later cooking restores benefit prohibition.

## Validation
- Machine validation: pass after `xlog run` and `xlog explain --format json` for all five scenarios.
- Human semantic validation remains required.
