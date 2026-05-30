# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_21`
- Branch: `encode/smicha86/u08/yd-69/seif-21-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_21/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/235
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:21`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:21` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:21 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:21` | `xlog/evidence/smicha86/u08/yd_69/seif_21/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_21_no_salt_roast_until_blood_drains` | `YD 69:21` | Where salt is unavailable, the meat should be roasted until its blood drains. | no_salt_roast_until_blood_drains | no |
| `claim_yd_69_21_cook_after_blood_drained_roast` | `YD 69:21` | After roasting until the blood drains, the meat may be cooked. | cook_after_blood_drained_roast | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_21.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_21/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_21/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_21.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers salt-unavailable roasting until blood drains and cooking after that roast. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms salt-available, unroasted, insufficient-roast, and non-meat cases do not trigger YD 69:21 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the roasting requirement from the later cooking permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records no source-level exception or conflict rows for this seif. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, and representative conditions are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_21/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_21/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_21/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_21/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_21/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The salt-unavailable roasting requirement is faithful.
- [ ] The cooking permission after blood-draining roast is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_21"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
