# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_2`
- Branch: `encode/smicha86/u08/yd-76/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:2` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:2` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_2_salted_roast_eaten_without_post_washing` | `YD 76:2` | Mechaber permits salting roast meat and eating it without post-washing, with no concern for blood in the salt. | salted_roast_no_post_washing | no |
| `claim_yd_76_2_delayed_salted_roast_requires_washing` | `YD 76:2` | A recorded opinion requires washing before roasting when meat stayed in salt long enough for salt to absorb blood. | delayed_salting_absorption_boundary | no |
| `claim_yd_76_2_rema_custom_wash_light_salt_immediate_roast` | `YD 76:2` | Rema records the custom to wash, lightly salt on the spit, and roast immediately. | rema_spit_roast_custom | no |
| `claim_yd_76_2_rema_no_wash_or_salt_bedieved_permitted_unless_salting_duration` | `YD 76:2` | Rema permits after the fact if custom wash or light salting was not done, unless salting duration elapsed. | rema_bedieved_boundary_salting_duration | no |
| `claim_yd_76_2_hollow_poultry_same_as_other_poultry` | `YD 76:2` | Rema treats hollow unstuffed poultry like other poultry for this roasting rule. | hollow_poultry_roasting_equivalence | no |
| `claim_yd_76_2_stuffed_poultry_treated_as_cooked_requires_salting` | `YD 76:2` | Stuffed poultry is treated as cooked and requires salting. | stuffed_poultry_cooked_status | no |
| `claim_yd_76_2_turn_spit_custom_no_bedieved_concern` | `YD 76:2` | Custom is not to turn the spit often, but frequent turning does not invalidate after the fact. | spit_turning_custom_bedieved | no |
| `claim_yd_76_2_roast_for_later_cooking_requires_half_roast` | `YD 76:2` | Later cooking is permitted after roasting to half-cooked, fit-to-eat status. | later_cooking_after_half_roast | no |
| `claim_yd_76_2_post_roast_washing_custom_bedieved_permitted` | `YD 76:2` | Post-roast washing is the custom, but omission is permitted after the fact because fire draws out blood. | post_roast_washing_custom_bedieved | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies salted roast no-post-washing, Rema spit custom, stuffed poultry, later cooking after half-roast, and bedieved post-roast washing. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies underspecified non-roast, unstuffed poultry without the boundary marker, missing half-roast, and washed-after-roast cases do not trigger watched outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies immediate versus delayed salting, delayed-salt forbiddance without washing, and stuffed versus unstuffed poultry boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts for delayed salt, stuffed poultry, and lchatchila/bedieved boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_2/explain/*.json`
- Scenario result rows: positive 8, negative 0, boundary 7, conflict 6, provenance 32.
- Runtime rerun note: `xlog/evidence/smicha86/u08/yd_76/seif_2/runtime-rerun-note.yaml`
- Prior-slice regression replay attempt: `xlog/evidence/smicha86/u08/yd_76/seif_2/regression-attempt.yaml`
- Full prior-slice replay is not claimed for this slice because current host CPU contention made replay impractical in this turn. Merge validation should rerun it when the host clears.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The salted-roast no-post-washing rule is faithful.
- [ ] The delayed-salting washing boundary is faithful.
- [ ] The Rema custom of washing, light salting, and immediate roasting is faithful.
- [ ] The Rema bedieved boundary around salting duration is faithful.
- [ ] Hollow unstuffed poultry and stuffed poultry are distinguished correctly.
- [ ] Spit-turning custom, later-cooking after half-roast, and post-roast washing boundaries are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
