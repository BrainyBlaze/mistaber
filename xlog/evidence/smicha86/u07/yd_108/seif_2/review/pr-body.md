# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_2`
- Branch: `encode/smicha86/u07/yd-108/seif-2-refresh`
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
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | context for siman 108 |
| `Shulchan Arukh, Yoreh De'ah 108:2` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all `claim_yd_108_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:2` | `xlog/evidence/smicha86/u07/yd_108/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_2_separate_pots_permitted_even_small_closed_uncovered` | `YD 108:2` | Separate-pot cooking permits the food even in a small closed oven with uncovered pot mouths. | separate_pots_cooking_permission | no |
| `claim_yd_108_2_rema_permission_requires_slightly_open_oven` | `YD 108:2` | Rema limits that permission to an oven that is slightly open. | rema_slightly_open_condition | no |
| `claim_yd_108_2_sealed_oven_forbidden` | `YD 108:2` | An oven sealed on all sides like Shabbat insulation forbids the separate-pot case. | sealed_oven_stringency | no |
| `claim_yd_108_2_some_stringent_bedieved_uncovered_pots` | `YD 108:2` | Some authorities forbid even bedieved when issur and heter are cooked uncovered. | stringent_bedieved_uncovered_pots | no |
| `claim_yd_108_2_great_loss_lenient` | `YD 108:2` | In a great-loss case one may rely on the lenient view. | great_loss_leniency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching separate-pot, slightly-open, sealed, stringent uncovered, and great-loss cases produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Roasting and incomplete separate-pot condition sets produce no YD 108:2 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates Mechaber small-closed permission, Rema slight-opening limit, sealed-oven stringency, and great-loss exception. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records source-level exceptions and two source-level conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exceptions, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_2/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u07/yd_108/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_2/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Mechaber separate-pot cooking permission is faithful.
- [ ] Rema slight-opening condition and sealed-oven stringency are faithful.
- [ ] The uncovered-pot bedieved stringency is represented accurately.
- [ ] The great-loss leniency is represented accurately.
- [ ] Source-level exceptions and conflicts are represented accurately.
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
- `changes_requested`
- `domain_escalation_required`
