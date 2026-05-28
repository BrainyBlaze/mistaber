# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_3`
- Branch: `encode/smicha86/u08/yd-69/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:3` | `xlog/evidence/smicha86/u08/yd_69/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:3` | `xlog/evidence/smicha86/u08/yd_69/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_3_fine_flour_salt_not_used` | `YD 69:3` | Mechaber rules not to use flour-fine salt for salting meat in the ordinary salting context. | fine_salt_salting_prohibition | no |
| `claim_yd_69_3_overly_coarse_falling_salt_not_used` | `YD 69:3` | Mechaber rules not to use overly coarse salt that does not remain on the meat. | coarse_falling_salt_salting_prohibition | no |
| `claim_yd_69_3_rema_fine_salt_permitted_when_no_other` | `YD 69:3` | Rema permits flour-fine salt when no other salt is available. | no_other_salt_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_3.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_3/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Flour-fine salt with another salt available, overly coarse falling salt, and Rema's no-other-salt exception. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ordinary salt, coarse salt that stays on meat, flour-fine salt outside salting meat, and non-meat do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates other-salt-available from no-other-salt, and falling coarse salt from coarse salt that stays on meat. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures the Rema no-other-salt exception boundary against the flour-fine salt prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception, conflict, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_3/explain/*.json`
- Regression evidence: 122 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_3/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_3/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_3/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The flour-fine salt prohibition is faithful.
- [ ] The overly coarse falling salt prohibition is faithful.
- [ ] The Rema no-other-salt exception is faithful.
- [ ] The other-salt-available versus no-other-salt boundary is faithful.
- [ ] The falling coarse salt versus coarse salt that stays on meat boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_3"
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
