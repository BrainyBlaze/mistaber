# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_4`
- Branch: `encode/smicha86/u08/yd-73/seif-4-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_4/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/245
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 73 |
| `Shulchan Arukh, Yoreh De'ah 73:4` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 73:4 claim ids |
| `Shulchan Arukh, Yoreh De'ah 73:4` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_4_oven_liver_below_required` | `YD 73:4` | In top-opening Talmudic ovens, liver roasted with meat should be below the meat. | oven_liver_below_requirement | no |
| `claim_yd_73_4_oven_bedieved_permitted` | `YD 73:4` | If the oven placement was not followed, the case is permitted after the fact. | oven_bedieved_permission | no |
| `claim_yd_73_4_spit_with_meat_lchatchila_forbidden` | `YD 73:4` | On spits by the fire, roasting liver with meat is initially forbidden even with liver below. | spit_lchatchila_prohibition | no |
| `claim_yd_73_4_salted_liver_roast_with_meat_permitted` | `YD 73:4` | Rema permits salted liver to roast with meat even above the meat. | rema_salted_liver_permission | no |
| `claim_yd_73_4_salted_liver_blood_reduced_like_meat` | `YD 73:4` | Rema's rationale is that salting reduced the liver's blood and it is like meat on meat. | rema_salted_liver_rationale | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_4/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers oven placement, bedieved permission, spit prohibition, and salted-liver permission/rationale. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms underspecified oven/spit/salted cases do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates oven bedieved permission from salted-liver rationale. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records oven placement versus bedieved and spit prohibition versus salted-liver permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_4/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_73/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_4/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_4/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Top-opening oven placement is represented faithfully.
- [ ] The oven bedieved permission is distinguished from lchatchila placement.
- [ ] Spit roasting prohibition is distinguished from Rema's salted-liver exception.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s73_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
