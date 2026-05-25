# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u01_s87_seif_10`
- Branch: `encode/smicha86/u01/yd-87/seif-10`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_10/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:10`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:10` | `xlog/evidence/smicha86/u01/yd_87/seif_10/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_10_initial_cooling_precaution`, `claim_yd_87_10_after_fact_no_concern_before_salt_or_day`, `claim_yd_87_10_salted_or_day_forbidden_rennet`, `claim_yd_87_10_liquid_rennet_requires_sixty`, `claim_yd_87_10_solid_rennet_no_sixty_needed`, `claim_yd_87_10_initially_liquid_solidified_treated_liquid`, `claim_yd_87_10_loss_leniency`, `claim_yd_87_10_dried_stomach_skin_permitted` |
| `Shulchan Arukh, Yoreh De'ah 87:10` | `xlog/evidence/smicha86/u01/yd_87/seif_10/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:10` | `xlog/evidence/smicha86/u01/yd_87/seif_10/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_10_initial_cooling_precaution` | `YD 87:10` | Initially, stomach milk should not be left in the stomach until the milk cools there. | rule | no |
| `claim_yd_87_10_after_fact_no_concern_before_salt_or_day` | `YD 87:10` | After the fact there is no concern unless the stomach milk was salted in the stomach or remained there one day. | boundary | no |
| `claim_yd_87_10_salted_or_day_forbidden_rennet` | `YD 87:10` | Salted stomach milk or stomach milk that remained one day is forbidden for setting milk. | rule | no |
| `claim_yd_87_10_liquid_rennet_requires_sixty` | `YD 87:10` | Liquid forbidden stomach milk used as rennet forbids unless the permitted milk has sixty times against it. | rule | no |
| `claim_yd_87_10_solid_rennet_no_sixty_needed` | `YD 87:10` | Solid stomach milk does not forbid cheese even without sixty. | boundary | no |
| `claim_yd_87_10_initially_liquid_solidified_treated_liquid` | `YD 87:10` | Initially liquid stomach milk that later solidified has the law of liquid. | classification | no |
| `claim_yd_87_10_loss_leniency` | `YD 87:10` | Rema records a lenient view and allows relying on it in a case of loss. | exception | no |
| `claim_yd_87_10_dried_stomach_skin_permitted` | `YD 87:10` | Salted stomach skin dried like wood and lacking meat moisture may be filled with milk. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_10.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_10/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_10/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `source_claim` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `supports_claim` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `authority` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `world` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `holds_in` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `item` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `exception_to` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_10.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u01/yd_87/seif_10/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | After-the-fact unsalted stomach milk, solid rennet, and dried stomach skin permissions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Initial cooling, salting in the stomach, and one-day standing generate prohibitions with no scenario-local permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Liquid stomach milk requires sixty, solid stomach milk does not, and initially liquid then solidified follows liquid law. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Case-of-loss leniency conflicts with strict initially-liquid-then-solidified liquid law. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_10/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_10/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_10/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u01/yd_87/seif_10/regression/seif_9/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_10/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u01_s87_seif_10"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
