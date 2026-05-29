# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s104_seif_2`
- Branch: `encode/smicha86/u06/yd-104/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_104/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 104:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 104` | `xlog/evidence/smicha86/u06/yd_104/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_104_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 104:2` | `xlog/evidence/smicha86/u06/yd_104/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 104:2` | `xlog/evidence/smicha86/u06/yd_104/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_104_2_liquids_spoiled_no_sixty` | `YD 104:2` | A mouse in wine, oil, or other liquids certainly spoils taste; sixty is not required. | permission_rule | no |
| `claim_yd_104_2_rema_fat_same_rule` | `YD 104:2` | Rema applies the spoiled-taste rule to fat when no stricter hot-pouring concern is present. | rema_extension | no |
| `claim_yd_104_2_stringent_hot_pouring_fat_forbids` | `YD 104:2` | Some are stringent when hot fat was poured daily and the mouse may have been present; all is forbidden even with sixty. | stringent_boundary | no |
| `claim_yd_104_2_solid_fat_place_removal_permits` | `YD 104:2` | Solid fat is permitted by removing the place around the mouse when hot-pouring concern is absent or disproven, by double doubt. | permission_boundary | no |
| `claim_yd_104_2_repulsive_fat_not_synagogue_lamp` | `YD 104:2` | Repulsive fat may not be used for synagogue lighting. | use_prohibition | no |
| `claim_yd_104_2_large_loss_rely_lenient` | `YD 104:2` | In great loss, one may rely on lenient opinions. | loss_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u06_s104_seif_2.xlog`
- `xlog/scenarios/smicha86/u06/yd_104/seif_2/*.xlog`
- `xlog/evidence/smicha86/u06/yd_104/seif_2/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_104/smicha86_u06_s104_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | All source-matching outcomes fire across no-sixty liquid permission, fat extension, strict fat boundary, solid-fat double doubt, synagogue use, and great loss. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing required source conditions produce no YD 104:2 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates no-sixty liquid permission from strict hot-pouring fat and solid-fat place-removal cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the stricter opinion and great-loss leniency without adding an internal conflict fact. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, and rule support are queryable, and no conflict fact is introduced. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_104/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_104/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_104/seif_2/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_104/seif_2/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Strict hot-pouring doubt, solid-fat double doubt, synagogue-use restriction, and great-loss leniency are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s104_seif_2"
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
