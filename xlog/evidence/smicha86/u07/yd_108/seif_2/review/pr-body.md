# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_2`
- Branch: `encode/smicha86/u07/yd-108/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:2` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:2` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_2_separate_pots_permitted_even_small_closed_uncovered` | `YD 108:2` | Mechaber permits permitted and forbidden foods cooked in separate pots in one oven, even in a small closed oven with uncovered pot mouths. | separate_pot_cooking_permission | no |
| `claim_yd_108_2_rema_permission_requires_slightly_open_oven` | `YD 108:2` | Rema limits the separate-pot cooking permission to an oven that is slightly open. | rema_slightly_open_oven_condition | no |
| `claim_yd_108_2_sealed_oven_forbidden` | `YD 108:2` | Rema forbids the separate-pot case when the oven is sealed on all sides like Shabbat hot-food insulation. | sealed_oven_stringency | no |
| `claim_yd_108_2_some_stringent_bedieved_uncovered_pots` | `YD 108:2` | Some authorities forbid bedieved when the permitted and forbidden foods were cooked uncovered in separate vessels. | stringent_bedieved_uncovered_pots | no |
| `claim_yd_108_2_great_loss_lenient` | `YD 108:2` | In a great-loss case, the separate-pot sealed or uncovered-vessel stringency may be treated leniently. | great_loss_leniency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching separate-pot permission, Rema open-oven condition, sealed-oven stringency, stringent bedieved uncovered-pots view, and great-loss leniency produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Roasting, incomplete separate-pot, missing food-pair, missing shabbat-style sealing, missing bedieved, and missing great-loss condition sets do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates Mechaber small closed uncovered permission, Rema slightly-open permission, sealed-oven stringency, and great-loss leniency. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records Rema sealed-oven limitation against the Mechaber permission and great-loss reliance against the stringent uncovered-pots view. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_2/explain/*.json`
- Regression evidence: 112 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The distinction between roasting and separate-pot cooking is faithful.
- [ ] The Mechaber permission for separate pots in a small closed oven with uncovered pot mouths is faithful.
- [ ] The Rema requirement for a slightly open oven is faithful.
- [ ] The sealed-oven/Shabbat-insulation stringency is faithful.
- [ ] The stricter bedieved uncovered-vessels view is faithful.
- [ ] The great-loss leniency is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_2"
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
