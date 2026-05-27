# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_7`
- Branch: `encode/smicha86/u07/yd-108/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:7` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:7` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_7_idolatry_aromatics_smell_forbidden` | `YD 108:7` | It is forbidden to smell aromatics of idolatry. | idolatry_aromatics_smell_prohibition | no |
| `claim_yd_108_7_kilayim_hakerem_aromatics_smell_forbidden` | `YD 108:7` | It is forbidden to smell aromatics of kilayim of the vineyard. | kilayim_hakerem_aromatics_smell_prohibition | no |
| `claim_yd_108_7_orlah_aromatics_smell_forbidden` | `YD 108:7` | It is forbidden to smell aromatics of orlah. | orlah_aromatics_smell_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_7.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_7/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_7/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Idolatry, kilayim-of-the-vineyard, and orlah aromatics each produce a smelling prohibition. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ordinary aromatics, missing smelling use, or missing aromatic-item status do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the three prohibited source categories while preserving the same source-level outcome family. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Proves no internal dispute/conflict fact is introduced because the seif states a uniform prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_7/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_7/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_7/explain/*.json`
- Regression evidence: 117 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_7/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_7/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_7/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The idolatry-aromatics smell prohibition is faithful.
- [ ] The kilayim-of-the-vineyard-aromatics smell prohibition is faithful.
- [ ] The orlah-aromatics smell prohibition is faithful.
- [ ] The no-internal-conflict modeling is acceptable for this uniform seif.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_7"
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
