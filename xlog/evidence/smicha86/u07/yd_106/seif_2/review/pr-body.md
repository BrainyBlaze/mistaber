# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s106_seif_2`
- Branch: `encode/smicha86/u07/yd-106/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_106/seif_2/evidence-manifest.yaml`
## Human Reviewer req
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 106:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| src ref | MCP evidence file | Version or language notes | Used for claim ids |
| `Shulchan Arukh, Yoreh De'ah 106` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_106_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 106:2` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/seif-text.json` | Hebrew src fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 106:2` | `xlog/evidence/smicha86/u07/yd_106/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | src ref | Claim summary | Encoding role | Needs escalation |
| `claim_yd_106_2_no_remove_pot_contents_while_forbidden_piece_inside` | `YD 106:2` | While the forbidden-fat piece remains in a hot pot with sixty against the fat, no pot contents should be removed. | hot_pot_precaution | no |
| `claim_yd_106_2_no_remove_forbidden_piece_before_cooling` | `YD 106:2` | The forbidden-fat piece should not be removed first before the pot cools. | hot_piece_precaution | no |
| `claim_yd_106_2_leave_pot_until_cool_remedy` | `YD 106:2` | The Mechaber remedy is to leave the pot and contents untouched until cool. | cooling_remedy | no |
| `claim_yd_106_2_rema_remove_forbidden_piece_and_rest_permitted` | `YD 106:2` | Under Rema's CHaN custom, the forbidden piece is removed and the rest is permitted. | rema_custom_boundary | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_106/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_106/seif_2/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_106/smicha86_u07_s106_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| positive | Source-matching hot-pot, cooling-remedy, and Rema custom cases produce their encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing required conditions do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates hot-pot removal cautions from the cooling remedy and Rema removal/rest-permitted boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema's removal custom as a source-level boundary against the Mechaber no-first-removal instruction. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, and boundary conflict are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_106/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_106/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_106/seif_2/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_106/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] src references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited src.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The hot-pot no-removal caution preserves the remaining-sixty concern.
- [ ] The cooling remedy is faithful to the Mechaber instruction.
- [ ] Rema's CHaN removal/rest-permitted boundary is faithful.
- [ ] The source-level conflict boundary is acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u07_s106_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
