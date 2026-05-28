# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_10`
- Branch: `encode/smicha86/u08/yd-69/seif-10`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_10/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:10`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_10/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_10_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:10` | `xlog/evidence/smicha86/u08/yd_69/seif_10/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:10` | `xlog/evidence/smicha86/u08/yd_69/seif_10/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_10_worker_trusted_with_customs_and_adult_inout` | `YD 69:10` | Mechaber relies on the worker's statement that meat was rinsed after salting when the worker knows Jewish practice and an adult Jew was coming and going. | worker_trust_adult_inout | no |
| `claim_yd_69_10_worker_trusted_with_customs_and_child` | `YD 69:10` | Mechaber also relies on the worker's statement when a discerning child was present as the monitoring safeguard. | worker_trust_child_present | no |
| `claim_yd_69_10_rema_mesiach_lefi_tumo_sufficient` | `YD 69:10` | Rema treats a casual, unprompted statement that the meat was washed well as sufficient trust evidence. | casual_statement_sufficient | no |
| `claim_yd_69_10_rema_inout_sufficient_due_fear` | `YD 69:10` | Rema treats Jewish or discerning-child traffic as sufficient because a worker who knows Jewish practice is afraid to deviate. | inout_fear_sufficient | no |
| `claim_yd_69_10_rema_disobeyed_no_wash_instruction_forbidden` | `YD 69:10` | Rema forbids the meat and rejects reliance on the worker when the worker violated an explicit instruction not to wash without permission. | disobedience_reliance_rejection | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_10.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_10/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_10/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_10.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Worker final-rinse uncertainty cases produce Mechaber adult/child trust, Rema casual-statement trust, Rema supervision trust, and Rema disobedience prohibition outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing meat, custom knowledge, supervision/casual statement, or disobedience categories do not trigger the slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates child supervision, casual statement, and explicit-instruction disobedience boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records disobedience exceptions and the trust-versus-no-fear review boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, conditions, exceptions, and conflict boundary are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_10/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_10/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_10/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_10/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_10/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_10/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_10/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The Mechaber adult coming-and-going trust pathway is faithful.
- [ ] The Mechaber discerning-child trust pathway is faithful.
- [ ] The Rema casual-statement sufficiency pathway is faithful.
- [ ] The Rema Jewish or child traffic sufficiency due to fear is faithful.
- [ ] The explicit-instruction disobedience prohibition and no-reliance boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_10"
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
