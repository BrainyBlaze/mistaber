# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s109_seif_1`
- Branch: `encode/smicha86/u07/yd-109/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_109/seif_1/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/213
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 109:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 109` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 109 |
| `Shulchan Arukh, Yoreh De'ah 109:1` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all `claim_yd_109_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 109:1` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary for claim splitting | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_109_1_same_kind_one_in_two_separate_eating_permitted` | `YD 109:1` | Same-kind dry-in-dry one-in-two mixture permits separate eating of the pieces. | same_kind_dry_mixture_separate_eating_permission | no |
| `claim_yd_109_1_same_kind_all_three_together_forbidden` | `YD 109:1` | The same-kind dry-in-dry mixture may not be eaten all together. | same_kind_dry_mixture_all_together_prohibition | no |
| `claim_yd_109_1_yesh_osrim_one_person_sequential_forbidden` | `YD 109:1` | A stricter opinion forbids one person from eating the pieces even sequentially. | one_person_sequential_eating_stringency | no |
| `claim_yd_109_1_rema_lechatchila_sequential_stringency` | `YD 109:1` | Rema accepts the one-person sequential-eating stringency as lechatchila practice. | rema_lechatchila_stringency | no |
| `claim_yd_109_1_extra_chumra_discard_or_give_one_piece` | `YD 109:1` | Discarding one piece or giving it to a non-Jew is an optional chumra, not the core rule. | optional_extra_chumra | no |
| `claim_yd_109_1_unlike_kind_dry_mixture_requires_sixty` | `YD 109:1` | Unlike-kind dry-in-dry mixtures require sixty when the forbidden piece is not recognized. | unlike_kind_sixty_requirement | no |
| `claim_yd_109_1_no_distinction_biblical_rabbinic_unlike_kind` | `YD 109:1` | The unlike-kind sixty requirement applies the same way to rabbinic and biblical prohibitions. | biblical_rabbinic_no_distinction | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_109/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_109/seif_1/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching same-kind dry-in-dry, Rema lechatchila, extra-chumra, and unlike-kind dry cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Recognized pieces, presentable pieces, insufficient one-in-two ratio, and wet unlike-kind mixtures produce no YD 109:1 dry-mixture outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Confirms the unlike-kind dry-mixture sixty rule applies without distinguishing rabbinic from biblical prohibition. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the one-person sequential eating dispute and Rema lechatchila limitation against the Mechaber separate-eating permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exception facts, conflict facts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_109/seif_1/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u07/yd_109/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_109/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_109/seif_1/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_109/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Same-kind dry-in-dry one-in-two separate-eating permission is faithful.
- [ ] All-three-together prohibition is faithful.
- [ ] One-person sequential eating dispute and Rema lechatchila stringency are faithful.
- [ ] Optional discard/give-to-non-Jew chumra is correctly non-core.
- [ ] Unlike-kind dry-mixture sixty requirement is faithful.
- [ ] Biblical/rabbinic no-distinction boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u07_s109_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
