# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_4`
- Branch: `encode/smicha86/u08/yd-76/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:4` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:4` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_4_knife_cut_unsalted_roast_before_full_roast_forbidden` | `YD 76:4` | A recorded opinion forbids cutting unsalted under-roasted meat near the fire with a knife because the knife absorbs blood. | knife_cut_under_roasted_unsalted_meat_boundary | no |
| `claim_yd_76_4_skewer_used_for_unsalted_roast_forbidden` | `YD 76:4` | A recorded opinion forbids the skewer used for unsalted roasting. | unsalted_roast_skewer_boundary | no |
| `claim_yd_76_4_leaving_roast_on_skewer_after_fire_and_flow_forbidden` | `YD 76:4` | A recorded opinion forbids leaving hot roast on the skewer after removal from fire once blood flow has stopped, lest it reabsorb blood. | hot_roast_left_on_skewer_reabsorption_boundary | no |
| `claim_yd_76_4_some_permit_all_cases_custom_permit` | `YD 76:4` | A permissive view permits all disputed knife, skewer, and post-fire skewer cases, and this is the custom. | custom_permits_disputed_roasting_cases | no |
| `claim_yd_76_4_rema_lchatchila_careful_bedieved_permit` | `YD 76:4` | Rema records lchatchila care and bedieved permission. | rema_lchatchila_careful_bedieved_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the knife, skewer, post-fire skewer, permissive custom, and Rema lchatchila/bedieved outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies fully roasted, salted-skewer, still-flowing, and underspecified disputed cases do not trigger watched outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies under-roasted versus fully roasted knife cutting, skewer after unsalted roasting, stopped-flow skewer reabsorption, and Rema bedieved boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflict and exception_to facts between restrictive opinions, custom permission, and Rema lchatchila/bedieved boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_4/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_4/explain/*.json`
- Scenario result rows: positive 8, negative 0, boundary 6, conflict 8, provenance 18.
- Runtime note: `xlog/evidence/smicha86/u08/yd_76/seif_4/runtime-note.yaml`
- Prior-slice regression is deferred under current host CPU contention and is not claimed as pass evidence: `xlog/evidence/smicha86/u08/yd_76/seif_4/regression-deferred.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The under-roasted unsalted-knife restriction is faithful.
- [ ] The skewer restriction is faithful.
- [ ] The post-fire stopped-flow skewer reabsorption concern is faithful.
- [ ] The permissive custom is represented correctly.
- [ ] Rema's lchatchila care and bedieved permission are represented correctly.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
