# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_7`
- Branch: `encode/smicha86/u02/yd-91/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:7` after linked commentary and upstream source-chain expansion.
Machine validation passed, but semantic fidelity still requires human halakhic review.

## Source Chain Summary
- Primary text: `Shulchan Arukh, Yoreh De'ah 91:7`
- Selected linked/commentary/upstream sources: 41
- Skipped linked sources: 1, with reason recorded
- Selected source families: Taz/Turei Zahav, Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Rabbi Akiva Eiger, Mateh Yehonatan, Arukh HaShulchan, Chullin, Pesachim, Mishneh Torah/Rambam, Sefer Mitzvot Gadol
- Direct HTTP retrieval: 0
- Manual transcription: 0
- Selected sources missing fetched artifact: 0
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_7/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_7/source-fetch-log.yaml`

## Second-Pass Re-Encoding
- First-pass claims with explicit outcome: 5/5
- First-pass rules with explicit outcome: 7/7
- Source claims/support facts: 54/57
- Source facts are isolated in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7_sources.xlog`
- Normative rules remain in `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7.xlog`
- New public predicates: none
- Second-pass semantics: raw meat salt-degree boundary, hot-roast kelipah, cracks/spices full prohibition with no-sixty caveat, Rema baked/cooked extension, cold-stringency/great-loss limits, hot-into-cold mechanics, hot-lower-liquid boundary, milk-target permissibility, and pickled-as-cooked open boundary

## Machine Validation Evidence
- Command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u02_s91_seif_7 --evidence-dir xlog/evidence/smicha86/u02/yd_91/seif_7 --scenario-dir xlog/scenarios/smicha86/u02/yd_91/seif_7 --module-path xlog/programs --memory-mb 16`
- Scenario rows: positive 3, negative 4, boundary 11, conflict 7, provenance 110
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_7/explain/*.json`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_7/second-pass-outcomes.yaml`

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
  slice_id: "smicha86_u02_s91_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
