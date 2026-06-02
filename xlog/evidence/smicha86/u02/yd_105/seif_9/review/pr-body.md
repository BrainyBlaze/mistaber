# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u02_s105_seif_9`
- Branch: `encode/smicha86/u02/yd-105/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_9/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 105:9` after commentary and upstream source-chain expansion.

Approval is semantic approval of the law encoding at the commit listed above; merge still requires post-review machine validation.

## Second-Pass Source-Chain Expansion
This update expands the source chain for `Shulchan Arukh, Yoreh De'ah 105:9`, reruns source-claim decomposition, reruns ontology grounding, refreshes XLOG scenarios, and records second-pass outcomes for every first-pass claim and rule.

- Parsed existing `sources/seif-links.json`.
- Selected 142 relevant linked sources after major-source triage; skipped 21 with reasons in `linked-source-selection.yaml`.
- Fetched selected linked texts only through Sefaria MCP; direct HTTP/manual source retrieval count is 0.
- Updated source claims to 148 total source claims with 154 rule-support links.
- Recorded second-pass outcomes for 6 first-pass claims and 12 first-pass rules; missing second-pass outcomes: 0.
- Public predicate grounding coverage is 14/14 with high-confidence canonical reuse complete.

Selected source families include Shulchan Arukh cross-references, Taz, Yad Avraham, Shakh, Chullin, Pesachim, Rambam/Mishneh Torah, Sefer Mitzvot Gadol, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti, R. Akiva Eiger, Arukh HaShulchan, and Nekudot HaKesef.

## What Changed In The Second Pass
- Salting to an inedible-because-of-salt level is encoded as hot enough to require kelipah.
- Actual chelev salted with meat is encoded as requiring sixty against the chelev.
- Other pieces salted together require individual sixty and do not combine without gravy.
- Touch uncertainty is represented with separate outcomes for possible touch to all pieces and known-one-touched majority cases.
- Rema's custom to measure salting with sixty like cooking is represented as an authority custom.
- Rema's non-fatty prohibition exception, including chametz on Pesach, remains kelipah-only.
- Source-chain facts are isolated in `smicha86_u02_s105_seif_9_sources.xlog` with one source-chain provenance support rule so normative scenario evaluation stays separate from source-chain provenance output.

## Evidence Files
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_9/linked-source-selection.yaml`
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_9/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_9/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_9/second-pass-outcomes.yaml`
- Ontology grounding: `xlog/evidence/smicha86/u02/yd_105/seif_9/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_9/validation-report.md`
- QA run: `xlog/evidence/smicha86/u02/yd_105/seif_9/qa-run.yaml`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_9.xlog`
- Source-chain XLOG module: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_9_sources.xlog`
- Scenarios: `xlog/scenarios/smicha86/u02/yd_105/seif_9/*.xlog`
- Run transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_9/transcripts/*.run.txt`
- Explain JSON: `xlog/evidence/smicha86/u02/yd_105/seif_9/explain/*.json`

## Machine Validation
Real XLOG validation was rerun with `xlog/tools/run_xlog_slice_validation.py --memory-mb 128`.

| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 4 | pass |
| negative | 1 | pass |
| boundary | 5 | pass |
| conflict | 7 | pass |
| provenance | 302 | pass |

Regression rerun: YD 87:1 through YD 87:11, YD 105:1, YD 105:2, YD 105:3, YD 105:4, YD 105:5, YD 105:6, YD 105:7, and YD 105:8 all passed.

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
  slice_id: "smicha86_u02_s105_seif_9"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
