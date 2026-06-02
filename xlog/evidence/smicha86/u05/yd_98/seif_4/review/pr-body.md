# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_4`
- Branch: `encode/smicha86/u05/yd-98/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:4` after commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Second-Pass Source Expansion
- Parsed existing `sources/seif-links.json`: 74 linked refs.
- Selected 59 major linked refs and 2 upstream refs; skipped 15 later/cross-siman refs with reasons in `linked-source-selection.yaml`.
- Fetched selected texts through Sefaria MCP only; direct non-MCP retrieval count is 0.
- Added source-chain coverage for Tur, Beit Yosef, Bavli Chullin, Yerushalmi Orlah, Rambam, Shakh, Taz, Baer Hetev, Beer HaGolah, Gra, Kaf HaChayim, Peri Megadim, Kereti, Peleti, Yad Avraham, and SA cross-refs YD 69/90/94.

## Second-Pass Encoding Changes
- Preserved/refined all first-pass direct YD 98:4 rules with explicit outcomes in `source-claims.yaml`.
- Added source-chain claims for rabbinic whole-item measurement, half-full-pot vapor, salting/irui/kevisha boundaries, salted-as-hot Rambam boundary, metal-spoon practice, cold-water fat removal only after sixty, new-pot source chain, same-pot Gra boundary, Peleti/Kereti objection, and Yad Avraham salting-spread boundary.
- Kept existing canonical predicates only: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome`, and `conflict`.
- Encoded Peleti/Kereti same-pot tension as a conflict/boundary for human semantic review, not as a silent replacement of Rema/Gra.

## Evidence Files
- Source selection: `xlog/evidence/smicha86/u05/yd_98/seif_4/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u05/yd_98/seif_4/source-fetch-log.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_98/seif_4/source-claims.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u05/yd_98/seif_4/second-pass-outcomes.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u05/yd_98/seif_4/grounding-ledger.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_4/validation-report.md`
- Final manifest: `xlog/evidence/smicha86/u05/yd_98/seif_4/evidence-manifest.yaml`

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Core and source-chain measurement rows. | XLOG constraints | `transcripts/positive.run.txt` |
| negative | Non-ben-yomo, salting/irui, and cold-water-without-sixty negatives. | XLOG constraints | `transcripts/negative.run.txt` |
| boundary | Salting/irui/kevisha, Rambam salted-hot, cold-water-after-sixty, and Yad Avraham boundaries. | XLOG constraints | `transcripts/boundary.run.txt` |
| conflict | Metal spoon, new-pot/same-pot, and Peleti/Kereti conflicts. | XLOG constraints | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_4/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_4/explain/*.json`
- Commentary source-chain gate: `linked-source-selection.yaml` plus `sources/linked/*.json`
- Second-pass re-encoding gate: `second-pass-outcomes.yaml`
- Regression evidence: `xlog/evidence/smicha86/u05/yd_98/seif_4/regression-summary.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source-chain evidence.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, exception, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u05_s98_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `rejected`, `domain_escalation_required`.
