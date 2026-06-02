# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_4`
- Branch: `encode/smicha86/u02/yd-105/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_4/evidence-manifest.yaml`

## Second-Pass Source-Chain Expansion

This update reworks the existing PR in place with commentary/upstream source-chain expansion and mandatory second-pass re-encoding for Shulchan Arukh Yoreh De'ah 105:4.

- Parsed existing `sources/seif-links.json`.
- Selected 35 relevant linked sources after triage; skipped 14 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Updated source claims to 43 total source claims with 117 rule-support links.
- Recorded first-pass claim/rule outcomes in `second-pass-outcomes.yaml`; no first-pass claim/rule is missing an outcome.

Selected source families include Taz, Shakh, Yad Avraham, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, R. Akiva Eiger, Chullin, Rambam/Mishneh Torah, Sefer Mitzvot Gadol, and Mateh Yehonatan.

## What Changed In The Encoding

The second pass preserves the core YD 105:4 Shulchan Arukh/Rema rules and adds commentary-grounded boundaries:

- gravy spreading that can forbid the whole stew;
- roast contact requiring netilah rather than whole-mixture prohibition;
- roasted thigh with gid and roasted forbidden/permitted piece contact cases;
- outside-gravy, no-stir/no-cover netilah boundary;
- Rashi full-in-gravy and Ri partial-in-gravy whole-prohibition views;
- stirred-or-covered gravy spreading cases;
- source-chain provenance for commentary and upstream derivation support.

## Evidence Files

- Source selection: `xlog/evidence/smicha86/u02/yd_105/seif_4/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_4/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_4/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_4/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_4/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_4/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_4/qa-run.yaml`
- Final manifest: `xlog/evidence/smicha86/u02/yd_105/seif_4/evidence-manifest.yaml`

## Machine Validation

All validation used real XLOG scenario constraints; no transcript/string-substring oracle was used. The refreshed validation run used `--memory-mb 16`.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 3 | pass |
| negative | 2 | pass |
| boundary | 4 | pass |
| conflict | 4 | pass |
| provenance | 160 | pass |

Regression rerun: YD 87:1 through YD 87:11, YD 105:1, YD 105:2, and YD 105:3 all passed. Evidence is under `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/`.

## Reviewer Checklist

- [ ] Selected commentary/upstream sources are sufficient for YD 105:4.
- [ ] Source claims faithfully summarize the cited sources.
- [ ] Second-pass XLOG rules preserve/refine the first-pass law without unsupported assumptions.
- [ ] Commentary-introduced disputes, exceptions, worlds, and boundaries are represented faithfully.
- [ ] Ontology reuse is acceptable; no new public predicate is proposed.
- [ ] Scenario coverage is adequate for human review.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
