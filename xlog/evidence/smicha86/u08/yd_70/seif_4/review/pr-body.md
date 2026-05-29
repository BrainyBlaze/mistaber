# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_4`
- Branch: `encode/smicha86/u08/yd-70/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_4/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_70_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 70:4` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 70:4` | `xlog/evidence/smicha86/u08/yd_70/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_4_both_lean_klipah_limit` | `YD 70:4` | Mechaber limits the previous klipah-only salting-contact rule to cases where both pieces are lean. | both_lean_klipah_boundary | no |
| `claim_yd_70_4_one_fatty_lower_salted_treifah_spreads_all` | `YD 70:4` | Mechaber rules that a fatty-relevant contact case is prohibited throughout when the salted treifah is below. | fatty_lower_treifah_spread_rule | no |
| `claim_yd_70_4_lean_treifah_fatty_kosher_spreads_all` | `YD 70:4` | Mechaber treats a lean forbidden piece with a fatty permitted piece as a whole-piece spread case when the salted treifah is below. | lean_issur_fatty_heter_spread_rule | no |
| `claim_yd_70_4_lower_salted_treifah_tataah_gavar` | `YD 70:4` | The lower salted treifah condition is grounded in tataah gavar. | lower_piece_dominates_reason | no |
| `claim_yd_70_4_rema_refer_to_yd_105_practice` | `YD 70:4` | Rema records Yoreh Deah 105 as the practice reference for this fatty salting case. | cross_reference_context | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to` | 2 | boundary predicate | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies both-lean klipah, fatty lower-treifah spread, lean-treifah/fatty-kosher spread, and lower-dominates outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies fatty upper-position, missing-contact, missing-salted-treifah, and unrelated bland-contact cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies both-lean klipah-only cases remain separate from fatty lower-treifah whole-piece spread and fatty upper non-trigger cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the fatty spread claims are encoded as exception boundaries on the both-lean klipah limit and that no authority conflict is asserted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, authority contexts, conditions, and exception boundaries are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_4/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_70/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_4/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_70/seif_4/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_70/seif_4/regression-summary.yaml`
- Regression result: 144 target prior slices, 144 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_4/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The both-lean limitation on the klipah-only rule is faithful.
- [ ] The fatty lower-salted-treifah whole-piece spread rule is faithful.
- [ ] The lean-treifah/fatty-kosher case is faithful.
- [ ] The tataah-gavar/lower-dominates condition is faithful.
- [ ] The YD 105 practice pointer is represented at the right level and not over-encoded.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
