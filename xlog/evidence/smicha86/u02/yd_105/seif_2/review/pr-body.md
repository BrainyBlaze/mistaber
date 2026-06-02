# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_2`
- Branch: `encode/smicha86/u02/yd-105/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_2/evidence-manifest.yaml`

## Second-Pass Source-Chain Expansion

This update reworks the existing PR in place with commentary/upstream source-chain expansion and mandatory second-pass re-encoding.

- Parsed existing `sources/seif-links.json`.
- Selected 38 relevant linked sources after triage; skipped 25 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Added `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_2_sources.xlog`.
- Updated source claims from 6 first-pass Shulchan Arukh claims to 44 total source claims with 97 rule-support links.
- Recorded first-pass claim/rule outcomes in `second-pass-outcomes.yaml`; no first-pass claim/rule is missing an outcome.

Selected source families include Taz, Shakh, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Bavli Shabbat, Rambam/Mishneh Torah, Pri Megadim, Kereti, Peleti, R. Akiva Eiger, Nekudot HaKesef, and Shulchan Arukh cross-references.

## What Changed In The Encoding

The second pass preserves the core YD 105:2 Shulchan Arukh rules and adds commentary-grounded boundaries:

- first-vessel yad-soledet and off-fire first-vessel status;
- first-vessel below-yad-soledet rinse/no-prohibition boundary;
- second-vessel non-cooking from Bavli, Rambam, OC 318, Gra, and Kaf HaChayim;
- Taz/Maharshal strictness for yad-soledet second vessel versus Shakh/Nekudot no-whole-prohibition limits;
- lchatchila/no-loss peel caution versus bedieved/major-loss rinse leniency;
- irui, stopped-irui, repeated-irui, spoon-pour doubt, and vessel-sixty boundaries;
- hot-solid/gush handling and yad-soledet uncertainty.

## Evidence Files

- Source selection: `xlog/evidence/smicha86/u02/yd_105/seif_2/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_2/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_2/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_2/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_2/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_2/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_2/qa-run.yaml`
- Final manifest: `xlog/evidence/smicha86/u02/yd_105/seif_2/evidence-manifest.yaml`

## Machine Validation

All validation used real XLOG scenario constraints; no transcript/string-substring oracle was used. The refreshed validation run used `--memory-mb 16`.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 5 | pass |
| negative | 8 | pass |
| boundary | 15 | pass |
| conflict | 14 | pass |
| provenance | 141 | pass |

Regression rerun: YD 87:1 through YD 87:11 and YD 105:1 all passed. Evidence is under `xlog/evidence/smicha86/u02/yd_105/seif_2/regression/`.

## Reviewer Checklist

- [ ] Selected commentary/upstream sources are sufficient for YD 105:2.
- [ ] Source claims faithfully summarize the cited sources.
- [ ] Second-pass XLOG rules preserve/refine the first-pass law without unsupported assumptions.
- [ ] Commentary-introduced disputes, exceptions, worlds, and boundaries are represented faithfully.
- [ ] Ontology reuse is acceptable; no new public predicate is proposed.
- [ ] Scenario coverage is adequate for human review.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
