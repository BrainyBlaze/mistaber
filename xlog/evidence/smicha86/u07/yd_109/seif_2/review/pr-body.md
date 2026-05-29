# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s109_seif_2`
- Branch: `encode/smicha86/u07/yd-109/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_109/seif_2/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/214
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 109:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 109` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 109 |
| `Shulchan Arukh, Yoreh De'ah 109:2` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all `claim_yd_109_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 109:2` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary for claim splitting | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_109_2_cooked_together_without_sixty_forbidden` | `YD 109:2` | A dry-in-dry mixture already nullified one-in-two is forbidden after being cooked together without sixty, even for separate eating. | cooked_together_without_sixty_prohibition | no |
| `claim_yd_109_2_may_add_to_sixty_before_cooking` | `YD 109:2` | Before cooking, one may add enough permitted matter to reach sixty and then cook the dry mixture together. | add_to_sixty_before_cooking_permission | no |
| `claim_yd_109_2_adding_to_sixty_not_mevatel_issur` | `YD 109:2` | The permitted pre-cooking addition to sixty is not barred as mevatel issur. | no_mevatel_issur_for_pre_cooking_addition | no |
| `claim_yd_109_2_rema_known_before_cooking_all_permitted` | `YD 109:2` | Rema records a lenient view permitting everything when the mixture was known before cooking. | rema_known_before_cooking_leniency | no |
| `claim_yd_109_2_loss_rely_on_lenient_permit` | `YD 109:2` | In significant loss, Rema allows relying on the lenient view. | significant_loss_lenient_reliance | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_109/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_109/seif_2/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching cooked-without-sixty, pre-cooking sixty addition, Rema known-before-cooking, and loss-reliance cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases without prior one-in-two nullification, without cooking, without reaching sixty, or without known-before-cooking status do not trigger YD 109:2 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Checks all-together eating after cooking without sixty and exact/more-than sixty addition boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema's known-before-cooking and significant-loss leniencies as tensions against the cooked-without-sixty prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exception facts, conflict facts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_109/seif_2/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u07/yd_109/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_109/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_109/seif_2/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_109/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Cooked-together-without-sixty prohibition is faithful.
- [ ] Pre-cooking addition to sixty and no-mevatel-issur boundary are faithful.
- [ ] Rema known-before-cooking leniency is faithful.
- [ ] Significant-loss reliance on lenient authorities is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u07_s109_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
