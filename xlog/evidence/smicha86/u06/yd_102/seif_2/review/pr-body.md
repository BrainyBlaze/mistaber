# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s102_seif_2`
- Branch: `encode/smicha86/u06/yd-102/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_102/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 102:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 102` | `xlog/evidence/smicha86/u06/yd_102/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_102_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 102:2` | `xlog/evidence/smicha86/u06/yd_102/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 102:2` | `xlog/evidence/smicha86/u06/yd_102/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_102_2_future_permit_certain_counts` | `YD 102:2` | A future permit certain to arrive counts as davar sheyesh lo matirin. | future_permit_certain_scope | no |
| `claim_yd_102_2_permit_in_hand_without_loss_counts` | `YD 102:2` | A permissive act in the person's control and available without loss counts as davar sheyesh lo matirin. | permit_in_hand_without_loss_scope | no |
| `claim_yd_102_2_uncertain_not_in_hand_excluded` | `YD 102:2` | A matter not in the person's control and not certain to become permitted is not judged as davar sheyesh lo matirin. | uncertain_not_in_hand_exclusion | no |
| `claim_yd_102_2_doubtful_treifah_egg_excluded` | `YD 102:2` | A doubtful tereifah egg mixture is not davar sheyesh lo matirin because the permit is neither certain nor in hand. | doubtful_treifah_egg_application | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_2.xlog`
- `xlog/scenarios/smicha86/u06/yd_102/seif_2/*.xlog`
- `xlog/evidence/smicha86/u06/yd_102/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_102/smicha86_u06_s102_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Future-certain permit, in-hand no-loss permit, uncertain not-in-hand exclusion, and doubtful-treifah egg exclusion all fire. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases lacking certainty, control, no-loss, or doubtful-treifah facts produce no YD 102:2 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | In-hand no-loss still counts, while uncertain and not-in-hand remains excluded and cannot receive the positive classification. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Exclusion claims are recorded as `exception_to` the positive scope claims and block positive classification pressure for doubtful-treifah cases. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support links, and exception links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_102/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_102/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_102/seif_2/explain/*.json`
- Regression evidence: 94 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_102/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_102/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s102_seif_2"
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
