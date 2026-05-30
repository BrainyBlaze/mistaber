# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_2`
- Branch: `encode/smicha86/u08/yd-73/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_2/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/243
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 73 |
| `Shulchan Arukh, Yoreh De'ah 73:2` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 73:2 claim ids |
| `Shulchan Arukh, Yoreh De'ah 73:2` | `xlog/evidence/smicha86/u08/yd_73/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_2_chalitah_preparation_path` | `YD 73:2` | Liver scalded in vinegar or boiling liquid, punctured, and cleared of internal blood vessels is the preparation case. | chalitah_preparation_conditions | no |
| `claim_yd_73_2_by_law_cooking_permitted` | `YD 73:2` | By baseline law, that prepared liver may be cooked. | baseline_cooking_permission | no |
| `claim_yd_73_2_gaonim_forbid_lchatchila` | `YD 73:2` | The Geonim forbid using this chalitah path lechatchila. | gaonim_lchatchila_prohibition | no |
| `claim_yd_73_2_bedieved_permitted` | `YD 73:2` | If this was done, it is permitted bedieved. | bedieved_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_2/**`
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
| positive | Covers vinegar/boiling chalitah, baseline permission, Geonim lechatchila prohibition, and bedieved permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms missing puncture or missing vessel removal does not trigger permission outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates lechatchila prohibition from bedieved permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records baseline permission versus Geonim prohibition and lechatchila versus bedieved boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_2/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_73/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_2/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Vinegar and boiling-liquid chalitah are represented faithfully.
- [ ] Puncturing and blood-vessel removal are required for the baseline permission.
- [ ] Geonim lechatchila prohibition is distinguished from bedieved permission.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s73_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
