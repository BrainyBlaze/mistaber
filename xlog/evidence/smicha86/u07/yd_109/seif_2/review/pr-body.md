# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s109_seif_2`
- Branch: `encode/smicha86/u07/yd-109/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_109/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 109:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 109` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_109_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 109:2` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 109:2` | `xlog/evidence/smicha86/u07/yd_109/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_109_2_cooked_dry_bittul_requires_sixty` | `YD 109:2` | Previously nullified dry-in-dry pieces cooked together require sixty against the forbidden piece. | cooked_dry_bittul_sixty_requirement | no |
| `claim_yd_109_2_cooked_without_sixty_forbidden_even_separate` | `YD 109:2` | Cooking all pieces together without sixty forbids the mixture even for separate eating. | cooked_without_sixty_forbidden | no |
| `claim_yd_109_2_may_increase_to_sixty_before_cooking` | `YD 109:2` | Before cooking, one may add permitted food to bring the mixture up to sixty. | pre_cooking_sixty_increase_permission | no |
| `claim_yd_109_2_increase_to_sixty_not_mvatel_issur` | `YD 109:2` | Adding to sixty before cooking is not treated as forbidden deliberate nullification. | not_mvatel_issur | no |
| `claim_yd_109_2_known_before_cooking_lenient_view` | `YD 109:2` | A lenient view permits the cooked mixture when the dry mixture was known before cooking. | known_before_cooking_lenient_view | no |
| `claim_yd_109_2_rema_loss_rely_lenient` | `YD 109:2` | Rema permits relying on the known-before-cooking leniency in a loss case. | loss_leniency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_109/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_109/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cooked dry-in-dry without sixty, pre-cooking increase to sixty, known-before-cooking leniency, and Rema loss reliance. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Not cooked, no prior dry nullification, no increase to sixty, and wet-mixture cases do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Cooked-with-sixty and cooked-without-sixty boundary cases produce the expected Mechaber outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures the source tension between the Mechaber cooked-without-sixty prohibition and the known-before-cooking/loss leniencies. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exceptions, conflicts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_109/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_109/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_109/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_109/seif_2/explain/*.json`
- Regression evidence: 119 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_109/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_109/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_109/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The cooked dry-in-dry sixty requirement is faithful.
- [ ] The cooked-without-sixty prohibition, even for separate eating, is faithful.
- [ ] The permission to add up to sixty before cooking is faithful.
- [ ] The addition-to-sixty rule is correctly modeled as not prohibited deliberate nullification.
- [ ] The known-before-cooking lenient view is faithfully represented.
- [ ] The Rema loss-context reliance is faithfully represented.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s109_seif_2"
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
