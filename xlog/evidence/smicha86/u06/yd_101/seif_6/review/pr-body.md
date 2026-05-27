# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_6`
- Branch: `encode/smicha86/u06/yd-101/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:6` | `xlog/evidence/smicha86/u06/yd_101/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:6` | `xlog/evidence/smicha86/u06/yd_101/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_6_whole_beriah_or_presentable_piece_not_nullified` | `YD 101:6` | Beriah and presentable-piece non-nullification applies while the item remains whole. | whole_form_non_nullification_scope | no |
| `claim_yd_101_6_cut_crushed_lost_form_nullified` | `YD 101:6` | Cut or crushed items whose form is lost are nullified because they are no longer important. | lost_form_nullification | no |
| `claim_yd_101_6_post_mixture_unintentional_crushing_still_nullified` | `YD 101:6` | Lost-form nullification applies even after mixture and knowledge when crushing was not intended to nullify. | unintentional_post_mixture_scope | no |
| `claim_yd_101_6_intentional_crushing_prohibited_to_actor_and_beneficiary` | `YD 101:6` | Intentional crushing to nullify prohibits the result to the owner-crusher and beneficiary. | intentional_nullification_penalty | no |
| `claim_yd_101_6_rema_same_or_unlike_kind_no_difference` | `YD 101:6` | Rema treats same-kind and unlike-kind mixtures alike for this rule. | rema_species_kind_no_distinction | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_6.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_6/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Whole beriah/presentable-piece cases, lost-form cases, intentional-crushing penalties, and Rema same/unlike-kind outcomes all fire. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Underspecified presentable, cut, and intentional cases produce no YD 101:6 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Whole post-mixture item remains non-nullified; lost-form post-mixture known item is nullified when unintentional. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Lost-form and intentional-crushing limits are recorded as `exception_to` relations and a cut item does not receive the whole-piece non-nullification outcome. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, support links, and exception links are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_6/explain/*.json`
- Regression evidence: 92 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u06_s101_seif_6"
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
