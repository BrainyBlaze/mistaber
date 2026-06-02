# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_7`
- Branch: `encode/smicha86/u02/yd-105/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 105:7` after commentary and upstream source-chain expansion.

Approval is semantic approval of the law encoding at the commit listed above; merge still requires post-review machine validation.

## Second-Pass Source-Chain Expansion
This update expands the source chain for `Shulchan Arukh, Yoreh De'ah 105:7`, reruns source-claim decomposition, reruns ontology grounding, refreshes XLOG scenarios, and records second-pass outcomes for every first-pass claim and rule.

- Parsed existing `sources/seif-links.json`.
- Selected 57 relevant linked sources after major-source triage; skipped 10 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Updated source claims to 61 total source claims with 64 rule-support links.
- Recorded second-pass outcomes for 4 first-pass claims and 7 first-pass rules; missing second-pass outcomes: 0.
- Public predicate grounding coverage is 14/14 with high-confidence canonical reuse complete.

Selected source families include Taz, Shakh, Yad Avraham, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti, Peleti, R. Akiva Eiger, and Nekudot HaKesef.

## What Changed In The Second Pass
- Intrinsic forbidden-piece contact is encoded as forbidding the touched piece.
- A piece forbidden only by absorbed non-spreading prohibition is encoded as not forbidding another piece, even when roasted together.
- Absorbed naturally spreading prohibition is encoded as transferring in roast, hot-hot, and lower-hot upper-cold contact cases.
- Rema's vessel-absorbed prohibition exception is represented separately from the two-piece non-transfer rule.
- The conflict scenario verifies the Rema vessel exception and the two-piece non-transfer rule without introducing conflict facts.
- Linked commentary/upstream sources are represented through source-chain provenance claims and one source-chain support rule to keep XLOG union evaluation bounded.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_7/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_7/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_7/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_7/second-pass-outcomes.yaml`
- Ontology grounding: `xlog/evidence/smicha86/u02/yd_105/seif_7/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_7/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_7/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_7.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_7/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_7/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_7/explain/*.json`

## Machine Validation
Real XLOG validation was rerun with `xlog/tools/run_xlog_slice_validation.py --memory-mb 16`.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 1 | pass |
| negative | 2 | pass |
| boundary | 6 | pass |
| conflict | 4 | pass |
| provenance | 125 | pass |

Regression rerun: YD 87:1 through YD 87:11, YD 105:1, YD 105:2, YD 105:3, YD 105:4, YD 105:5, and YD 105:6 all passed.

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
  slice_id: "smicha86_u02_s105_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
