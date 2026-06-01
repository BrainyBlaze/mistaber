# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_1`
- Branch: `encode/smicha86/u02/yd-105/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_1/evidence-manifest.yaml`

## Second-Pass Source-Chain Expansion

This update reworks the existing PR in place with commentary/upstream source-chain expansion and mandatory second-pass re-encoding.

- Parsed existing `sources/seif-links.json`.
- Selected 91 relevant linked sources after triage; skipped 21 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Added `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_1_sources.xlog`.
- Updated source claims from 8 first-pass Shulchan Arukh/Rema claims to 99 total source claims with 201 rule-support links.
- Recorded first-pass claim/rule outcomes in `second-pass-outcomes.yaml`; no first-pass claim/rule is missing an outcome.

Selected source families include Taz, Tur, Yad Avraham, Shakh, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Bavli, Rambam, Pri Megadim, Kereti, Peleti, R. Akiva Eiger, Mateh Yehonatan, Arukh HaShulchan, and Nekudot HaKesef. The selection file documents why cross-siman, modern, responsa, or loose quoting links were not fetched.

## What Changed In The Encoding

The second pass preserves the core YD 105:1 Shulchan Arukh/Rema rules and adds commentary-grounded boundaries:

- vessel kavush dispute: Issur ve-Heter stringency vs Taz/Shakh bedieved leniency;
- outside-liquid portion dispute refined by Shakh/Kaf HaChayim, including fatty or sharp brine/vinegar limits;
- doubtful kavush refined into elapsed-time doubt, known-one-of-two-item doubt, and chazakah cases;
- meat-with-milk doubtful-kavush leniency limited when later cooking is intended;
- ordinary vinegar vs strong vinegar threshold dispute;
- continuous same-liquid requirement for the 24-hour threshold;
- solid-in-liquid requirement for kavush;
- brine peel-level and sixty-nullification boundaries.

## Evidence Files

- Source selection: `xlog/evidence/smicha86/u02/yd_105/seif_1/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_1/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_1/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_1/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_1/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_1/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_1/qa-run.yaml`
- Final manifest: `xlog/evidence/smicha86/u02/yd_105/seif_1/evidence-manifest.yaml`

## Machine Validation

All validation used real XLOG scenario constraints; no transcript/string-substring oracle was used.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 5 | pass |
| negative | 5 | pass |
| boundary | 10 | pass |
| conflict | 14 | pass |
| provenance | 300 | pass |

Regression rerun: YD 87:1 through YD 87:11 all passed. Evidence is under `xlog/evidence/smicha86/u02/yd_105/seif_1/regression/`.

## Reviewer Checklist

- [ ] Selected commentary/upstream sources are sufficient for YD 105:1.
- [ ] Source claims faithfully summarize the cited sources.
- [ ] Second-pass XLOG rules preserve/refine the first-pass law without unsupported assumptions.
- [ ] Commentary-introduced disputes and exceptions are represented faithfully.
- [ ] Ontology reuse is acceptable; no new public predicate is proposed.
- [ ] Scenario coverage is adequate for human review.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`
