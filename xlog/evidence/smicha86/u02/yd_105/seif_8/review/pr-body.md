# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_8`
- Branch: `encode/smicha86/u02/yd-105/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 105:8` after commentary and upstream source-chain expansion.

Approval is semantic approval of the law encoding at the commit listed above; merge still requires post-review machine validation.

## Second-Pass Source-Chain Expansion
This update expands the source chain for `Shulchan Arukh, Yoreh De'ah 105:8`, reruns source-claim decomposition, reruns ontology grounding, refreshes XLOG scenarios, and records second-pass outcomes for every first-pass claim and rule.

- Parsed existing `sources/seif-links.json`.
- Selected 22 relevant linked sources after major-source triage; skipped 2 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Updated source claims to 26 total source claims with 29 rule-support links.
- Recorded second-pass outcomes for 4 first-pass claims and 7 first-pass rules; missing second-pass outcomes: 0.
- Public predicate grounding coverage is 14/14 with high-confidence canonical reuse complete.

Selected source families include Taz, Shakh, Yad Avraham, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Chullin, Pri Megadim, and Kereti.

## What Changed In The Second Pass
- Mechaber's kidney roasted with its fat is encoded as kelipah-only because the membrane separates.
- Rema's accepted custom is encoded as forbidding kidney roasted with its fat like forbidden fat roasted with meat.
- The cooked kidney case is encoded as becoming neveilah and requiring sixty against the whole kidney.
- The diaphragm membrane extension is represented with the same cooked-case law.
- The conflict scenario represents the Mechaber kelipah rule and Rema accepted custom as an authority conflict.
- Linked commentary/upstream sources are represented through source-chain provenance claims and one source-chain support rule to keep XLOG union evaluation bounded.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_8/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_8/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_8/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_8/second-pass-outcomes.yaml`
- Ontology grounding: `xlog/evidence/smicha86/u02/yd_105/seif_8/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_8/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_8/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_8.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_8/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_8/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_8/explain/*.json`

## Machine Validation
Real XLOG validation was rerun with `xlog/tools/run_xlog_slice_validation.py --memory-mb 16`.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 2 | pass |
| negative | 2 | pass |
| boundary | 4 | pass |
| conflict | 6 | pass |
| provenance | 55 | pass |

Regression rerun: YD 87:1 through YD 87:11, YD 105:1, YD 105:2, YD 105:3, YD 105:4, YD 105:5, YD 105:6, and YD 105:7 all passed.

## Production Gates
- Direct non-MCP source retrieval count: 0.
- Selected linked sources missing fetched text or blocker: 0.
- First-pass claims/rules without second-pass outcome: 0.
- Public predicate grounding coverage: 100%.
- High-confidence canonical reuse: 100%.
- Rule-to-source and rule-to-provenance coverage: 100%.
- Scenario pass rate before human review: 100%.
- V1, V1a, V2, V3, V3a, V4, V5, V6, and V7 readiness gates are green or pending only on human verdict.

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, custom, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_8"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
