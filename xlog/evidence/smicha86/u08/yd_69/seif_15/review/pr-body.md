# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_15`
- Branch: `encode/smicha86/u08/yd-69/seif-15-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_15/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/229
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:15`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:15` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:15 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:15` | `xlog/evidence/smicha86/u08/yd_69/seif_15/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_15_bloody_meat_soaked_day_restricted_to_roasting` | `YD 69:15` | Mechaber records the view that blood-soiled meat soaked in water for twenty-four hours is restricted to roasting when no sixty-to-one water exception applies. | bloody_meat_soaked_day_restricted_to_roasting | no |
| `claim_yd_69_15_sixty_water_allows_cooking` | `YD 69:15` | Mechaber records that water containing sixty against the meat is an exception that allows the cooked-water path. | sixty_water_exception_allows_cooking | no |
| `claim_yd_69_15_rema_custom_forbids_even_roasting` | `YD 69:15` | Rema records the custom to forbid even roasting for the blood-soiled meat soaked a full day when the sixty-water exception is absent. | custom_forbids_even_roasting | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_15.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_15/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_15/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_15.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Blood-soiled meat soaked for twenty-four hours without sixty is restricted to roasting in the Mechaber world and forbidden even for roasting in the Rema custom; sixty water allows the cooking path. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Clean meat, less-than-day soaking, non-meat, missing duration, and missing blood-soil status do not trigger YD 69:15 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates no-sixty from sixty-water and twenty-four-hour soaking from less-than-day soaking. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the sixty-water exception and Rema's stricter custom as review-visible boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflict are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_15/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_15/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_15/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_15/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_15/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The twenty-four-hour soaking condition is faithful.
- [ ] The no-sixty-water roasting-only restriction is faithful.
- [ ] The sixty-water exception is faithful.
- [ ] Rema's custom forbidding even roasting is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_15"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
