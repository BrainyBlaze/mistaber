# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s104_seif_2`
- Branch: `encode/smicha86/u07/yd-104/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_104/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 104:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 104` | `xlog/evidence/smicha86/u07/yd_104/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_104_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 104:2` | `xlog/evidence/smicha86/u07/yd_104/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 104:2` | `xlog/evidence/smicha86/u07/yd_104/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_104_2_mouse_spoils_wine_oil_other_liquids` | `YD 104:2` | A mouse in wine, oil, or other liquids certainly spoils taste, so sixty is not required for its discharge. | baseline_rule | no |
| `claim_yd_104_2_rema_mouse_spoils_fat_no_sixty` | `YD 104:2` | Rema treats mouse-in-fat like the spoiling-taste liquid case, with no sixty requirement. | rema_rule | no |
| `claim_yd_104_2_daily_hot_pour_doubt_forbids_fat_even_sixty` | `YD 104:2` | The stringent fat opinion forbids all fat when daily hot pours create doubt the mouse was present during a hot pour, even with sixty. | stringent_opinion | no |
| `claim_yd_104_2_hard_fat_known_no_hot_pour_remove_place` | `YD 104:2` | Hard fat is permitted by removing the surrounding place when no hot-pour contact with the mouse is known or presumed. | rema_permission | no |
| `claim_yd_104_2_repulsive_fat_not_for_synagogue_lighting` | `YD 104:2` | Repulsive fat may not be used for synagogue lighting. | rema_use_restriction | no |
| `claim_yd_104_2_great_loss_lenient_fat_opinions` | `YD 104:2` | In great loss, Rema allows relying on lenient fat opinions. | rema_loss_leniency | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_2.xlog`
- `xlog/scenarios/smicha86/u07/yd_104/seif_2/*.xlog`
- `xlog/evidence/smicha86/u07/yd_104/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u07_s104_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Baseline liquid spoilage, Rema fat spoilage, strict hot-pour fat prohibition, hard-fat place removal, synagogue-lighting restriction, and great-loss leniency fire for source-matching cases. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing source conditions do not produce baseline liquid, strict hot-pour, hard-fat removal, or synagogue-lighting outcomes; broad fat spoilage remains scoped to fat cases. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates ordinary fat spoilage from hot-pour doubt, hard-fat removal from soft-fat uncertainty, and food permission from synagogue-lighting use. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the strict hot-pour fat opinion and great-loss leniency as a source-level tension. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, and the great-loss conflict fact are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_104/seif_2/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_104/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_104/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_104/seif_2/explain/*.json`
- Regression evidence: 105 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_104/seif_2/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_104/seif_2/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_104/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, strict-opinion, loss-leniency, and synagogue-use handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s104_seif_2"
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
