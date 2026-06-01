# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_14`
- Branch: `encode/smicha86/u02/yd-105/seif-14`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_14/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:14` after commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and copied source text were not used.

## Second-Pass Source Chain
- Selected linked sources: 12
- Skipped linked sources: 1 (`Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 96:51:1`, off-siman quoting link)
- Selection ledger: `xlog/evidence/smicha86/u02/yd_105/seif_14/linked-source-selection.yaml`
- Fetch ledger: `xlog/evidence/smicha86/u02/yd_105/seif_14/source-fetch-log.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_14/second-pass-outcomes.yaml`

The expanded chain includes Taz, Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, and Pri Megadim. Rambam, Mishnah, Torah, Tur, or Talmud sources are in scope when directly relevant; for this seif the direct fetched chain provides Tur/Tosafot source markers through Be'er HaGolah and Gra rather than standalone upstream text refs.

## What Changed In The Second Pass
- Preserved the first-pass sixty-against-salt permission and made the measurement explicit: sixty is against the whole salt, not an estimated blood quantity.
- Preserved the unwashed-salted-meat branch as sharing the same sixty-against-salt measurement.
- Refined the Rema rationale to derivative blood-absorbed salt only: the salt is not forbidden in itself, so its taste does not extend farther than the blood that caused the prohibition.
- Added boundaries for intrinsically forbidden taste-producing salt and blood-set/maamid salt instead of broadening the derivative-blood-salt permission.
- Kept linked source-chain provenance in `smicha86_u02_s105_seif_14_sources.xlog` so normative runtime scenarios stay bounded.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_14_blood_absorbed_salt_permitted_with_sixty` | `YD 105:14` | Blood-absorbed salt in a pot is permitted with sixty against the whole salt. | rule | no |
| `claim_yd_105_14_unwashed_salted_meat_permitted_with_sixty` | `YD 105:14` | Unwashed salted meat in a pot is permitted with sixty against the salt. | boundary | no |
| `claim_yd_105_14_rema_absorbed_salt_not_self_forbidden` | `YD 105:14` | Derivative blood-salt may be permitted despite salt taste because the salt is not forbidden in itself. | rationale | no |
| `claim_yd_105_14_requires_sixty_against_whole_salt` | linked Shakh/Ba'er Hetev/Kaf HaChayim | Sixty against absorbed blood alone is insufficient because the absorbed quantity is unknown. | measurement_refinement | no |
| `claim_yd_105_14_taste_producing_salt_boundary` | linked Taz/Gra/Pri Megadim | Taste-producing salt is not generally nullified while taste is perceptible. | boundary | no |
| `claim_yd_105_14_intrinsic_forbidden_salt_boundary` | linked Pri Megadim | Intrinsically forbidden salt is not covered by the derivative-blood-salt permission. | boundary | no |
| `claim_yd_105_14_blood_set_salt_boundary` | linked Kaf HaChayim/Pri Megadim | Blood-set salt is a separate boundary from salting-meat absorbed-blood salt. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_14_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_14/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_14/**`
- `xlog/goal-ledger.yaml`

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Blood-absorbed salt permission plus whole-salt measurement. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Lacking sixty blocks permission; intrinsic forbidden salt gets boundary outcomes only. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Unwashed salted meat branch and blood-set salt boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema derivative-salt permission despite taste plus explicit exception boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Base, second-pass, and linked source-chain claims/supports are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_14/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_14/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_14/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_14/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, rationale, exception, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover meaningful positive, negative, boundary, conflict, and provenance cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_14"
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
