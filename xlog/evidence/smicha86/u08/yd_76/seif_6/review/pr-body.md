# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_6`
- Branch: `encode/smicha86/u08/yd-76/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Pull request: `https://github.com/BrainyBlaze/mistaber/pull/184`
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:6` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:6` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_6_no_vessel_under_unsalted_roast_before_edible` | `YD 76:6` | Before the roast reaches the edible threshold, one should not place a vessel under unsalted roasting meat to collect its dripping fat. | pre_edible_unsalted_roast_drippings_collection_restriction | no |
| `claim_yd_76_6_vessel_collecting_drippings_permitted_after_edible` | `YD 76:6` | After the unsalted roast reaches the edible threshold, the vessel-collection restriction ceases. | post_edible_unsalted_roast_drippings_collection_permission | no |
| `claim_yd_76_6_threshold_is_fit_to_eat_by_this_roasting` | `YD 76:6` | The operative threshold is that the meat is fit to eat through this roasting. | edible_by_this_roasting_threshold_definition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_6.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_6/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `food`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies the before-threshold vessel restriction, the post-threshold vessel permission, and the threshold conclusion. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies salted meat and no-vessel cases do not trigger the seif 6 vessel-collection outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies the exact fit-to-eat-by-this-roasting threshold permits vessel collection. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies the pre-threshold restriction and post-threshold permission are recorded as a boundary/exception pair. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_6/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_6/pilot-red.txt`
- Initial red runtime blocker: `xlog/evidence/smicha86/u08/yd_76/seif_6/pilot-red-run-cuda-blocked.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_6/explain/*.json`
- Scenario result rows: positive 3, negative 0, boundary 2, conflict 4, provenance 11.
- Runtime note: `xlog/evidence/smicha86/u08/yd_76/seif_6/runtime-note.yaml`
- Prior-slice regression is deferred under current host CPU contention and is not claimed as pass evidence: `xlog/evidence/smicha86/u08/yd_76/seif_6/regression-deferred.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_6/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The pre-threshold vessel-collection restriction is faithful.
- [ ] The post-threshold vessel-collection permission is faithful.
- [ ] The fit-to-eat-by-this-roasting threshold is represented correctly.
- [ ] The restriction/permission boundary is represented correctly.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
