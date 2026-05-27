# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s107_seif_1`
- Branch: `encode/smicha86/u07/yd-107/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_107/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 107:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 107` | `xlog/evidence/smicha86/u07/yd_107/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_107_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 107:1` | `xlog/evidence/smicha86/u07/yd_107/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 107:1` | `xlog/evidence/smicha86/u07/yd_107/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_107_1_do_not_remove_eggs_until_cool` | `YD 107:1` | Many eggs cooked in their shells should not be removed from their cooking water until they cool. | mechaber_cooling_precaution | no |
| `claim_yd_107_1_cold_water_cooling_option` | `YD 107:1` | Cold water may be placed on the eggs to cool them, and only afterward may they be removed. | mechaber_cooling_remedy | no |
| `claim_yd_107_1_chick_left_last_without_sixty_concern` | `YD 107:1` | The cooling precaution is due to concern that an egg with a chick may remain with the last eggs when less than sixty remains. | mechaber_chick_concern | no |
| `claim_yd_107_1_stringent_egg_transfer_forbidden` | `YD 107:1` | Some authorities forbid all eggs when they were poured into a bowl and one is found treifah, due to concern that the forbidden egg remained last without sixty. | stringent_egg_transfer_view | no |
| `claim_yd_107_1_stringent_small_fish_batch_forbidden` | `YD 107:1` | The stringent concern also applies to small fish when an impure fish is found after the fish were not all poured into the bowl at once. | stringent_small_fish_batch_view | no |
| `claim_yd_107_1_rema_accepts_lenient_no_presumed_last_forbidden` | `YD 107:1` | The accepted Rema ruling permits in all cases because we do not presume the forbidden item remained last without sixty. | accepted_rema_lenient_view | no |
| `claim_yd_107_1_stringent_view_does_not_forbid_utensils` | `YD 107:1` | Even according to the stringent authorities, the cooking utensils are not forbidden because the utensil retains its presumptive status. | utensil_chazakah_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_107/smicha86_u07_s107_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_107/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_107/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_107/smicha86_u07_s107_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching egg cooling, chick concern, stringent transfer, accepted lenient, fish-batch, and utensil-boundary cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Incomplete condition sets do not trigger cooling, forbidden-food, lenient-permission, fish-batch, or utensil-boundary outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the no-removal cooling precaution, cold-water cooling option, lack-of-sixty concern, accepted no-presumption leniency, and utensil boundary. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema's accepted no-presumption leniency as a source-level boundary against the stringent egg and fish transfer prohibitions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and boundary conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_107/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_107/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_107/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_107/seif_1/explain/*.json`
- Regression evidence: 109 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_107/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_107/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_107/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The Mechaber egg-cooling precaution is faithful.
- [ ] The cold-water cooling option is faithful.
- [ ] The chick-left-last-without-sixty concern is faithful.
- [ ] The stringent egg-transfer and small-fish-batch views are represented accurately.
- [ ] The Rema accepted lenient view is faithful.
- [ ] The utensil chazakah boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s107_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `rejected`
- `domain_escalation_required`
