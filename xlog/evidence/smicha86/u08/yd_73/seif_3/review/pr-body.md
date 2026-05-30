# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_3`
- Branch: `encode/smicha86/u08/yd-73/seif-3-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_3/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/244
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 73 |
| `Shulchan Arukh, Yoreh De'ah 73:3` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 73:3 claim ids |
| `Shulchan Arukh, Yoreh De'ah 73:3` | `xlog/evidence/smicha86/u08/yd_73/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_3_cut_required_for_roasting` | `YD 73:3` | For roasting, liver requires cutting because of blood in the vessels. | mechaber_roasting_cut_requirement | no |
| `claim_yd_73_3_cut_after_roasting_if_missed` | `YD 73:3` | If the liver was not cut before roasting, it should be cut afterward. | mechaber_post_roast_cut_if_missed | no |
| `claim_yd_73_3_yesh_omrim_no_cut_for_roasting` | `YD 73:3` | Some authorities say no cutting is needed at all for roasting. | alternative_no_cut_for_roasting | no |
| `claim_yd_73_3_rema_custom_no_cut_lchatchila` | `YD 73:3` | Rema records the custom follows the no-cut view even initially. | rema_lchatchila_custom | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_3.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_3/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_3/**`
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
| positive | Covers Mechaber cutting requirement, post-roast correction, alternate no-cut view, and Rema lchatchila custom. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms underspecified roasting/cutting/custom conditions do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates post-roast correction from Rema initial no-cut custom. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Mechaber cutting requirement versus alternate no-cut view and Rema custom. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_3/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_73/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_3/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_3/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber's roasting cut requirement is represented faithfully.
- [ ] Post-roast cutting after a missed pre-roast cut is represented faithfully.
- [ ] The alternate no-cut view and Rema custom are distinguished from Mechaber.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s73_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
