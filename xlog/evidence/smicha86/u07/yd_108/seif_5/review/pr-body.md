# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_5`
- Branch: `encode/smicha86/u07/yd-108/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_5/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_5_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:5` | `xlog/evidence/smicha86/u07/yd_108/seif_5/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:5` | `xlog/evidence/smicha86/u07/yd_108/seif_5/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_5_smell_idolatrous_wine_for_quality_permitted` | `YD 108:5` | Smelling idolatrous wine through a barrel opening for quality assessment is permitted. | odor_quality_assessment_permission | no |
| `claim_yd_108_5_taste_without_swallowing_forbidden` | `YD 108:5` | Rema forbids tasting idolatrous wine even when the taster does not swallow. | taste_without_swallowing_prohibition | no |
| `claim_yd_108_5_sprinkle_benefit_forbidden_wine_forbidden` | `YD 108:5` | Rema forbids sprinkling idolatrous wine when that wine is forbidden for benefit. | benefit_forbidden_wine_sprinkling_prohibition | no |
| `claim_yd_108_5_sprinkle_ordinary_gentile_wine_permitted` | `YD 108:5` | Rema permits sprinkling ordinary gentile wine because benefit from that wine is permitted. | ordinary_gentile_wine_sprinkling_permission | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_5.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_5/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_5/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Odor-based quality checking is permitted, tasting without swallowing is forbidden, benefit-forbidden wine sprinkling is forbidden, and ordinary gentile wine sprinkling is permitted. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing barrel-hole, idolatrous-wine, benefit-status, or sprinkling conditions do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates smell from taste and benefit-forbidden sprinkling from benefit-permitted sprinkling. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the smell/taste boundary and the sprinkling benefit-status boundary. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_5/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_5/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_5/explain/*.json`
- Regression evidence: 115 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_5/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_5/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The odor-based quality assessment permission is faithful.
- [ ] The tasting-without-swallowing prohibition is faithful.
- [ ] The benefit-forbidden wine sprinkling prohibition is faithful.
- [ ] The ordinary gentile wine sprinkling permission is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_5"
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
