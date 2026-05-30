# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_1`
- Branch: `encode/smicha86/u08/yd-76/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_1/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/248
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:1` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 76:1 claim ids |
| `Shulchan Arukh, Yoreh De'ah 76:1` | `xlog/evidence/smicha86/u08/yd_76/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_1_roast_meat_no_salting_required` | `YD 76:1` | Meat for roasting does not require salting. | roast_meat_no_salting_requirement | no |
| `claim_yd_76_1_fire_draws_internal_blood` | `YD 76:1` | The reason is that fire draws out the blood within the roast by itself. | fire_draws_internal_blood_rationale | no |
| `claim_yd_76_1_external_blood_drip_requires_netilah` | `YD 76:1` | If other blood drips onto the roast, even cold blood, fire is not said to draw it out and the roast is forbidden to the depth of netilah. | external_blood_drip_netilah_boundary | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_1.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_1/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_1/**`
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
| positive | Covers roast-meat no-salting, internal blood fire rationale, and external cold blood netilah. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms non-roast and underspecified external-blood cases do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates internal blood handled by fire from external blood requiring netilah. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records external blood as the boundary to the internal-blood fire rationale. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exception, and conflict are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_1/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_76/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_1/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Roast meat no-salting is represented faithfully.
- [ ] The internal-blood fire rationale is represented faithfully.
- [ ] External blood is distinguished from blood within the roast.
- [ ] Cold external blood requiring netilah is represented faithfully.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s76_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
