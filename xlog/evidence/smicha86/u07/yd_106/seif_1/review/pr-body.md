# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s106_seif_1`
- Branch: `encode/smicha86/u07/yd-106/seif-1-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_106/seif_1/evidence-manifest.yaml`
## Human Reviewer req
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 106:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| src ref | MCP evidence file | Version or language notes | Used for claim ids |
| `Shulchan Arukh, Yoreh De'ah 106` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_106_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 106:1` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/seif-text.json` | Hebrew src fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 106:1` | `xlog/evidence/smicha86/u07/yd_106/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | src ref | Claim summary | Encoding role | Needs escalation |
| `claim_yd_106_1_pot_permitted_with_sixty_against_absorbed_issur` | `YD 106:1` | A pot is permitted when pot contents plus the absorbed piece have sixty against the absorbed forbidden amount. | permission_boundary | no |
| `claim_yd_106_1_absorbed_piece_remains_forbidden` | `YD 106:1` | The absorbed piece itself remains forbidden because the forbidden matter does not fully leave it. | prohibition_boundary | no |
| `claim_yd_106_1_blended_liquid_permitted_after_sixty_increase` | `YD 106:1` | Blended liquid matter that later reaches sixty against the forbidden amount becomes entirely permitted. | liquid_exception | no |
| `claim_yd_106_1_rema_dry_forbidden_piece_removed_if_recognized` | `YD 106:1` | Under Rema's CHaN custom, a dry already-forbidden piece remains forbidden and is removed if recognizable. | rema_custom_boundary | no |
| `claim_yd_106_1_rema_unrecognized_dry_piece_nullified_if_not_presentable` | `YD 106:1` | Under Rema, an unrecognized dry forbidden piece is nullified when not fit for honorable serving. | rema_nullification_boundary | no |
| `claim_yd_106_1_rema_liquid_all_permitted_with_sixty` | `YD 106:1` | Under Rema, already-forbidden liquid is fully permitted with sixty against the initially forbidden quantity. | rema_liquid_permission | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_106/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_106/seif_1/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| positive | All source-matching outcomes fire across absorbed-piece pot permission, the forbidden piece itself, blended-liquid permission, and Rema dry/liquid CHaN boundaries. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing source-required conditions produce no YD 106:1 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates pot permission from the absorbed piece's continued prohibition and contrasts both with blended-liquid permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema's dry/liquid CHaN boundary without adding an internal conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, and rule support are queryable, and no conflict fact is introduced. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_106/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_106/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_106/seif_1/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_106/seif_1/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] src references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited src.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Absorbed-piece pot permission is calculated against the absorbed forbidden amount.
- [ ] The absorbed piece itself remains forbidden where the source says the issur does not fully leave.
- [ ] The blended-liquid contrast is faithful.
- [ ] Rema's dry/liquid CHaN boundary and honorable-serving condition are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u07_s106_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
