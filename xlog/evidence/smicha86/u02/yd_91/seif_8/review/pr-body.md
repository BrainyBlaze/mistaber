# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_8`
- Branch: `encode/smicha86/u02/yd-91/seif-8`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_8/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:8` after linked commentary and upstream source-chain expansion.
Machine validation passed, but semantic fidelity still requires human halakhic review.

## Source Chain Summary
- Primary text: `Shulchan Arukh, Yoreh De'ah 91:8`
- Selected linked/commentary sources: 9
- Extra upstream sources: 7
- Skipped linked sources: 3, with reasons recorded
- Selected source families: Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pri Megadim, Rabbi Akiva Eiger, Torah, Mishnah, Mishneh Torah/Rambam, Shulchan Arukh YD 87:1, Shulchan Arukh YD 105:1
- Direct HTTP retrieval: 0
- Manual transcription: 0
- Selected sources missing fetched artifact: 0
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_8/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_8/source-fetch-log.yaml`

## Second-Pass Re-Encoding
- First-pass claims with explicit outcome: 2/2
- First-pass rules with explicit outcome: 4/4
- Source claims/support facts: 26/30
- Source facts are isolated in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_8_sources.xlog`
- Normative rules remain in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_8.xlog`
- New public predicates: none
- Second-pass semantics: cooked meat-in-milk Torah baseline, salted/pickled eating-only prohibition, non-cooking benefit permission, doubtful-pickling leniency, removed-from-fire heat-effect boundary, post-facto-only caveat, later-cooked benefit prohibition, and wild-animal/bird benefit permission

## Machine Validation Evidence
- Command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u02_s91_seif_8 --evidence-dir xlog/evidence/smicha86/u02/yd_91/seif_8 --scenario-dir xlog/scenarios/smicha86/u02/yd_91/seif_8 --module-path xlog/programs --memory-mb 16`
- Scenario rows: positive 2, negative 2, boundary 10, conflict 13, provenance 56
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_8/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_8/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_8/explain/*.json`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_8/second-pass-outcomes.yaml`

## Production Gates
- Direct non-MCP source retrieval count: 0
- Selected linked sources missing fetched text or blocker: 0
- First-pass claims/rules without second-pass outcome: 0
- Public predicate grounding coverage: 100%
- High-confidence canonical reuse: 100%
- Rule-to-source and rule-to-provenance coverage: 100%
- Scenario pass rate before human review: 100%
- V1, V1a, V2, V3, V3a, V4, V5, V6, and V7 readiness gates: green

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_8"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
