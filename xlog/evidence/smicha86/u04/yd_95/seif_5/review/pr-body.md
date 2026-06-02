# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u04_s95_seif_5`
- Branch: `encode/smicha86/u04/yd-95/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_5/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 95:5` after commentary and upstream source-chain expansion. Approval is semantic approval of the law encoding at the commit listed above; merge still requires post-approval validation rerun.

## Sources From Sefaria MCP

- Primary: `Shulchan Arukh, Yoreh De'ah 95:5`
- Direct major linked sources selected: Taz 95:16; Shakh 95:22; Ba'er Hetev 95:19; Kaf HaChayim 95:60-65; Beur HaGra 95:25; Be'er HaGolah 95:8; Chullin 112a:3; Rambam Forbidden Foods 9:25; Semag Negative Commandments 141; Peri Megadim MZ 95:16 and SD 95:22; Ben Ish Hai Beha'alotcha 18.
- Upstream baseline selected: Exodus 23:19; Exodus 34:26; Deuteronomy 14:21; Mishnah Chullin 8:1; Chullin 112a; Rambam Forbidden Foods 9:1 and 9:23; Tur YD 95; Beit Yosef YD 95.
- Selection/skips: `xlog/evidence/smicha86/u04/yd_95/seif_5/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u04/yd_95/seif_5/source-fetch-log.yaml`

Direct non-MCP source retrieval count: `0`.

## Second-Pass Changes

First-pass outcomes:

| First-pass item | Outcome | What changed |
| --- | --- | --- |
| `claim_yd_95_5_kutach_not_placed_next_to_salt` / `rule_yd_95_5_kutach_not_placed_next_to_salt` | refined | Commentary adds salt/vinegar rationale and stricter source-chain boundaries. |
| `claim_yd_95_5_kutach_may_be_placed_next_to_vinegar` / `rule_yd_95_5_kutach_may_be_placed_next_to_vinegar` | preserved | Taz/Shakh/Baer Hetev/Kaf HaChayim confirm the vinegar distinction. |
| `claim_yd_95_5_rema_uncovered_vessels_boundary` / `rule_yd_95_5_rema_covered_vessels_no_salt_concern` | split | Rema's covered-vessel boundary is preserved, but Rambam/Kaf HaChayim/Peri Megadim/Ben Ish Hai add covered-and-distant boundaries for all views. |
| `claim_yd_95_5_after_fact_kutach_salt_permitted_no_fall_concern` / `rule_yd_95_5_after_fact_kutach_salt_permitted_no_fall_concern` | refined | After-fact permission remains, with a separate lchatchila-use-of-salt boundary. |

New second-pass source-chain claims cover:

- why salt differs from vinegar;
- Chullin/Rambam source grounding for the exact case;
- Rambam-based covered/distant boundary;
- fixed placement versus temporary immediate-removal review boundary;
- after-fact permission versus lchatchila salt use;
- broader Torah/Mishnah/Rambam/Tur/Beit Yosef meat-milk baseline.

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_5.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_5_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_5/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_5/**`
- `xlog/tools/sefaria_mcp_fetch.py`
- `tests/xlog/test_sefaria_mcp_fetch.py`

Public predicate grounding coverage: `100%`. No new public predicate was introduced; the second pass reuses `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `conflict`, and `normative_outcome`.

## Validation Scenarios

| Scenario | Purpose | Output rows | Run evidence |
| --- | --- | ---: | --- |
| positive | Kutach may be placed next to vinegar. | 1 | `transcripts/positive.run.txt` |
| negative | Uncovered adjacent kutach and salt vessels produce the initial placement restriction. | 1 | `transcripts/negative.run.txt` |
| boundary | Covered-vessel, salt-vinegar, Talmud/Rambam, fixed/temporary, and upstream baseline boundaries are explicit. | 8 | `transcripts/boundary.run.txt` |
| conflict | After-fact permission remains an exception, with commentary refinements as explicit conflict/boundary rows. | 6 | `transcripts/conflict.run.txt` |
| provenance | Expanded source refs, source claims, and rule-support facts are queryable. | 47 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_5/validation-report.md`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u04/yd_95/seif_5/second-pass-outcomes.yaml`
- QA run: `xlog/evidence/smicha86/u04/yd_95/seif_5/qa-run.yaml`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_5/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_5/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_5/evidence-manifest.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_5 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_5 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_5 --module-path xlog/programs --memory-mb 16`
- Source refs: 27. Source claims: 10. Supports: 10. Selected linked sources: 17. Skipped linked sources: 2.

## Reviewer Checklist

- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Commentary/upstream claims match the cited sources.
- [ ] Second-pass outcomes are correct: preserved, refined, split, rejected, or escalated.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, exception, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
