# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_9`
- Branch: `encode/smicha86/u08/yd-69/seif-9`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_9/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:9`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_9/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_9_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:9` | `xlog/evidence/smicha86/u08/yd_69/seif_9/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:9` | `xlog/evidence/smicha86/u08/yd_69/seif_9/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_9_no_final_rinse_requires_sixty` | `YD 69:9` | Mechaber requires sixty against the surface salt when salted meat was cooked without the final post-salting rinse. | no_final_rinse_sixty_requirement | no |
| `claim_yd_69_9_rema_whole_pot_joins_sixty` | `YD 69:9` | Rema includes the full pot contents when measuring sixty against the salt. | whole_pot_sixty_measure | no |
| `claim_yd_69_9_rema_equal_pot_content_permits` | `YD 69:9` | Rema permits the pot when contents equal the unwashed piece, since the combined volume is treated as certainly sixty against the salt. | equal_pot_content_permission | no |
| `claim_yd_69_9_rema_no_sixty_forbidden_even_kli_sheini` | `YD 69:9` | Rema forbids the mixture without sixty even in a kli sheini when salt and brine remain active. | no_sixty_kli_sheini_forbidden | no |
| `claim_yd_69_9_rema_dried_meat_permitted_bedieved` | `YD 69:9` | Rema permits dried salted meat post facto even in a kli rishon because the dried meat is presumed to contain sixty against its salt. | dried_meat_bedieved_permission | no |
| `claim_yd_69_9_rema_lechatchila_hot_water_caution` | `YD 69:9` | Rema cautions lechatchila not to cook or hot-rinse even dried meat before the final rinse. | lechatchila_hot_water_caution | no |
| `claim_yd_69_9_rema_one_final_rinse_sufficient_bedieved` | `YD 69:9` | Rema permits cooked salted meat post facto after even one final rinse. | one_final_rinse_bedieved_permission | no |
| `claim_yd_69_9_rema_used_salt_not_reused` | `YD 69:9` | Rema forbids reusing salt that was already used for salting meat. | used_salt_reuse_prohibition | no |
| `claim_yd_69_9_rema_used_salt_not_eaten` | `YD 69:9` | Rema forbids eating used salting salt. | used_salt_eating_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_9.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_9/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_9/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_9.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cooked salted meat and used-salt cases produce sixty-requirement, pot-measurement, permission, prohibition, hot-water caution, one-rinse, and used-salt outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing meat, no-final-rinse, salt/tzir, bedieved, or used-salt categories do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates no-sixty kli-sheini prohibition, dried-meat bedieved permission, and one-rinse bedieved permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records final-rinse and dried-meat exceptions plus the bedieved-permission versus lechatchila-caution review boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support, authority context, conditions, exceptions, and conflict boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_9/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_9/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_9/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_9/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_9/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_9/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_9/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The no-final-rinse sixty requirement is faithful.
- [ ] The whole-pot inclusion in sixty is faithful.
- [ ] The equal-pot-content permission is faithful.
- [ ] The no-sixty kli-sheini prohibition with salt and tzir is faithful.
- [ ] The dried-meat bedieved permission is faithful.
- [ ] The lechatchila hot-water caution is faithful.
- [ ] The one-final-rinse bedieved permission is faithful.
- [ ] The used-salting-salt reuse and eating prohibitions are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_9"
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
