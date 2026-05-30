# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_5`
- Branch: `encode/smicha86/u08/yd-73/seif-5-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_5/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/246
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 73 |
| `Shulchan Arukh, Yoreh De'ah 73:5` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 73:5 claim ids |
| `Shulchan Arukh, Yoreh De'ah 73:5` | `xlog/evidence/smicha86/u08/yd_73/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_5_lchatchila_salt_liver_below_meat` | `YD 73:5` | Initially, liver should not be salted on top of meat, but below it. | mechaber_liver_salting_placement | no |
| `claim_yd_73_5_rema_custom_no_salt_liver` | `YD 73:5` | Rema records the custom not to salt liver at all, even by itself, and not to deviate from that custom. | rema_no_salting_custom | no |
| `claim_yd_73_5_light_salt_while_roasting` | `YD 73:5` | The permitted practice is only to salt the liver lightly while it is on the spit or fire for roasting. | rema_light_salting_roast_allowance | no |
| `claim_yd_73_5_bedieved_salted_liver_permitted` | `YD 73:5` | If liver was salted, whether alone or with meat and even on top of meat, everything is permitted. | rema_bedieved_salted_liver_permission | no |
| `claim_yd_73_5_attached_poultry_peel_stringency` | `YD 73:5` | Some say to peel a little around the liver if it is attached to poultry, but this is only a stringency. | attached_poultry_stringency | no |
| `claim_yd_73_5_wash_after_roasting_custom` | `YD 73:5` | The custom is to wash every liver after roasting because of blood stuck to it. | post_roast_washing_custom | no |
| `claim_yd_73_5_no_wash_bedieved_permitted` | `YD 73:5` | If the liver was not washed after roasting, it is permitted. | no_wash_bedieved_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_5.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_5/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_5/**`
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
| positive | Covers Mechaber placement, Rema no-salting custom, light-salting allowance, bedieved salted-liver permission, attached-poultry stringency, washing custom, and no-wash bedieved permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms underspecified placement/custom/bedieved cases do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates light-salting, salted-liver bedieved, and no-wash bedieved boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Mechaber/Rema custom tension and Rema exception boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_5/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_73/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_5/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_5/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber's liver-below-meat salting placement is represented faithfully.
- [ ] Rema's custom not to salt liver is distinguished from the Mechaber placement rule.
- [ ] Light salting while roasting is distinguished from the no-salting custom.
- [ ] Bedieved salted-liver permission is distinguished from the lchatchila custom.
- [ ] Attached-poultry peeling is represented as a stringency only.
- [ ] Post-roast washing custom is distinguished from no-wash bedieved permission.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s73_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
