# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_6`
- Branch: `encode/smicha86/u07/yd-108/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_6/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_6_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:6` | `xlog/evidence/smicha86/u07/yd_108/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:6` | `xlog/evidence/smicha86/u07/yd_108/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_6_spice_bag_from_idolatrous_wine_jar_smell_permitted` | `YD 108:6` | Smelling spices placed in idolatrous-wine jars is permitted for ordinary smelling. | ordinary_smell_permission | no |
| `claim_yd_108_6_spice_bag_from_idolatrous_wine_jar_havdalah_forbidden` | `YD 108:6` | Those same spices may not be used as havdalah spices. | havdalah_spice_use_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_6.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_6/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_6/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ordinary smelling is permitted and havdalah use is forbidden for spices placed in idolatrous-wine jars. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Spice cases without idolatrous-wine-jar placement do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates ordinary smell permission from havdalah-use prohibition. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the ordinary-smell versus havdalah-use boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception fact, and conflict fact are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_6/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_6/explain/*.json`
- Regression evidence: 116 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_6/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_6/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_6/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The ordinary smell permission is faithful.
- [ ] The havdalah-spice-use prohibition is faithful.
- [ ] The ordinary-smell versus havdalah-use boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_6"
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
