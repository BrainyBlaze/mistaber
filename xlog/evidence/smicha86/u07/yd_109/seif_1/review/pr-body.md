# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s109_seif_1`
- Branch: `encode/smicha86/u07/yd-109/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_109/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 109:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 109` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_109_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 109:1` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 109:1` | `xlog/evidence/smicha86/u07/yd_109/seif_1/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_109_1_same_kind_one_in_two_separate_eating_permitted` | `YD 109:1` | Same-kind dry-in-dry one-in-two mixture permits separate eating of the pieces. | same_kind_dry_mixture_separate_eating_permission | no |
| `claim_yd_109_1_same_kind_all_three_together_forbidden` | `YD 109:1` | The same-kind dry-in-dry mixture may not be eaten all together. | same_kind_dry_mixture_all_together_prohibition | no |
| `claim_yd_109_1_yesh_osrim_one_person_sequential_forbidden` | `YD 109:1` | A stricter opinion forbids one person from eating the pieces even sequentially. | one_person_sequential_eating_stringency | no |
| `claim_yd_109_1_rema_lechatchila_sequential_stringency` | `YD 109:1` | Rema accepts the one-person sequential-eating stringency as lechatchila practice. | rema_lechatchila_stringency | no |
| `claim_yd_109_1_extra_chumra_discard_or_give_one_piece` | `YD 109:1` | Discarding one piece or giving it to a non-Jew is an optional chumra, not the core rule. | optional_extra_chumra | no |
| `claim_yd_109_1_unlike_kind_dry_mixture_requires_sixty` | `YD 109:1` | Unlike-kind dry-in-dry mixtures require sixty when the forbidden piece is not recognized. | unlike_kind_sixty_requirement | no |
| `claim_yd_109_1_no_distinction_biblical_rabbinic_unlike_kind` | `YD 109:1` | The unlike-kind sixty requirement applies the same way to rabbinic and biblical prohibitions. | biblical_rabbinic_no_distinction | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_1.xlog`
- `xlog/scenarios/smicha86/u07/yd_109/seif_1/*.xlog`
- `xlog/evidence/smicha86/u07/yd_109/seif_1/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_109/smicha86_u07_s109_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Same-kind separate eating, all-together prohibition, Rema lechatchila stringency, optional chumra, and unlike-kind sixty requirement. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Recognized, presentable, insufficient one-in-two, and wet/unlike cases do not trigger this dry-in-dry slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Rabbinic and biblical unlike-kind dry mixtures both require sixty without distinction. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures the source tension between Mechaber separate-eating permission and stricter one-person sequential practice. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exceptions, conflicts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_109/seif_1/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_109/seif_1/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_109/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_109/seif_1/explain/*.json`
- Regression evidence: 118 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_109/seif_1/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_109/seif_1/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_109/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The same-kind dry-in-dry one-in-two permission is faithful.
- [ ] The all-three-together prohibition is faithful.
- [ ] The stricter one-person sequential-eating view and Rema lechatchila practice are faithful.
- [ ] The optional discard/give-one-piece chumra is modeled as optional rather than core law.
- [ ] The unlike-kind dry-in-dry sixty requirement is faithful.
- [ ] The no-distinction rule for rabbinic and biblical prohibitions is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s109_seif_1"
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
