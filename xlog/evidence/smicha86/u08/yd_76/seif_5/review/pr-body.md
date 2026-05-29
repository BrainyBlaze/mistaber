# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_5`
- Branch: `encode/smicha86/u08/yd-76/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:5` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:5` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_5_unsalted_roast_loaf_permitted_when_edible_to_most` | `YD 76:5` | A loaf on which unsalted roasted meat was cut remains permitted when the roast has reached the edible-to-most-people threshold. | loaf_permission_after_unsalted_roast_reaches_edible_threshold | no |
| `claim_yd_76_5_red_appearance_does_not_forbid_loaf` | `YD 76:5` | Red appearance on the loaf does not itself forbid the loaf once the roast is edible to most people. | red_appearance_boundary_for_loaf_permission | no |
| `claim_yd_76_5_rema_half_roasted_counts_as_edible_to_most` | `YD 76:5` | Rema explains the edible-to-most-people threshold as half-roasted. | rema_half_roasted_threshold_definition | no |
| `claim_yd_76_5_rema_meat_juice_without_loaf_permitted` | `YD 76:5` | Rema extends the permission to the meat juice itself even without a loaf. | rema_meat_juice_permission_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_5.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_5/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_5/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `food`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies loaf permission despite redness once edible to most people and Rema's meat-juice permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies an under-roasted red-loaf case does not trigger the seif 5 permissions. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies Rema's half-roasted threshold and the half-roasted loaf permission boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies red appearance is recorded as a source boundary resolved by the edible-roast threshold. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_5/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_5/explain/*.json`
- Scenario result rows: positive 3, negative 0, boundary 2, conflict 2, provenance 15.
- Runtime note: `xlog/evidence/smicha86/u08/yd_76/seif_5/runtime-note.yaml`
- Prior-slice regression is deferred under current host CPU contention and is not claimed as pass evidence: `xlog/evidence/smicha86/u08/yd_76/seif_5/regression-deferred.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The loaf permission after the edible-to-most threshold is faithful.
- [ ] Red appearance not forbidding the loaf is represented correctly.
- [ ] Rema's half-roasted threshold is represented correctly.
- [ ] Rema's meat-juice permission without a loaf is represented correctly.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_5"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
