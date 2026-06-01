# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_11`
- Branch: `encode/smicha86/u02/yd-105/seif-11`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_11/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:11` after commentary/upstream source-chain expansion and mandatory second-pass re-encoding.
All source material was fetched through Sefaria MCP.

## Second-Pass Source Chain
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_11/linked-source-selection.yaml`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u02/yd_105/seif_11/second-pass-outcomes.yaml`
- Selected linked sources: 15; skipped linked sources: 6
- Selected families include Taz, Yad Avraham, Shakh/Siftei Kohen, Shulchan Arukh YD 91:6, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, and Pri Megadim.

## What Changed In The Second Pass
- Preserved the first-pass lower fatty issur, upper kelipah, and Rema no-position custom branches.
- Added Kaf HaChayim's lean upper-issur kelipah exception under the Rema-side custom.
- Added Kaf HaChayim's doubtful-tereifah significant-loss/mitzvah leniency, permitting reliance on kelipah with added leniency factors.
- Isolated linked source/provenance facts in `smicha86_u02_s105_seif_11_sources.xlog`.

## Evidence Files
- Source fetch log: `xlog/evidence/smicha86/u02/yd_105/seif_11/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u02/yd_105/seif_11/source-claims.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u02/yd_105/seif_11/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_11/validation-report.md`
- XLOG program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_11.xlog`
- Source-chain program: `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_11_sources.xlog`

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Lower fatty salted issur requires sixty and is forbidden without it. | `transcripts/positive.run.txt` |
| negative | Lean upper issur remains kelipah-only and does not trigger Rema sixty. | `transcripts/negative.run.txt` |
| boundary | Lower fatty has-sixty boundary and safek/loss kelipah leniency. | `transcripts/boundary.run.txt` |
| conflict | Mechaber upper kelipah and Rema no-position custom conflict. | `transcripts/conflict.run.txt` |
| provenance | Source claims and support facts are queryable from the source-chain module. | `transcripts/provenance.run.txt` |

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_11"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `rejected`, `domain_escalation_required`.
