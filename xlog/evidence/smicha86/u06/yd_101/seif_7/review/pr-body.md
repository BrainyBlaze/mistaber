# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_7`
- Branch: `encode/smicha86/u06/yd-101/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_7/evidence-manifest.yaml`
## Human Reviewer req
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| src ref | MCP evidence file | Version or language notes | Used for claim ids |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:7` | `xlog/evidence/smicha86/u06/yd_101/seif_7/sources/seif-text.json` | Hebrew src fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:7` | `xlog/evidence/smicha86/u06/yd_101/seif_7/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | src ref | Claim summary | Encoding role | Needs escalation |
| `claim_yd_101_7_single_cut_piece_permitted` | `YD 101:7` | A single cut piece from the mixture is permitted either way. | single_cut_piece_permission | no |
| `claim_yd_101_7_no_presumption_to_permit_all` | `YD 101:7` | One cut piece does not create a presumption that the forbidden piece was cut so all pieces are permitted. | no_single_cut_global_presumption | no |
| `claim_yd_101_7_if_cut_was_forbidden_all_would_be_permitted` | `YD 101:7` | If the cut piece was the forbidden piece, the prohibition has lost presentable whole-piece status. | forbidden_source_side_of_either_way_reason | no |
| `claim_yd_101_7_if_cut_was_permitted_it_is_permitted` | `YD 101:7` | If the cut piece was permitted, that piece remains permitted by its own status. | permitted_source_side_of_either_way_reason | no |
| `claim_yd_101_7_majority_cut_pieces_permitted_whole_forbidden` | `YD 101:7` | If most pieces were cut, all cut pieces are permitted and the whole pieces remain forbidden. | majority_cut_partition_rule | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_7.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_7/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_7/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| positive | Single-cut either-way permission, source-specific reasons, and majority-cut cut/whole partition outcomes fire. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Underspecified cut, whole, and majority-only cases produce no YD 101:7 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Single-cut remaining whole pieces remain forbidden; majority-cut cut pieces are permitted while whole pieces remain forbidden. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The no-presumption rule blocks the unsupported whole-mixture permission pressure and is recorded as an exception relation. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | src ref, claims, support links, and exception links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_7/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_7/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] src references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited src.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u06_s101_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
