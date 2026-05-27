# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_4`
- Branch: `encode/smicha86/u07/yd-108/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_108_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:4` | `xlog/evidence/smicha86/u07/yd_108/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 108:4` | `xlog/evidence/smicha86/u07/yd_108/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_108_4_hot_bread_open_wine_barrel_forbidden` | `YD 108:4` | Hot bread opposite the open bung of an idolatrous-wine barrel is forbidden because it absorbs wine aroma. | hot_bread_open_idolatrous_wine_barrel_prohibition | no |
| `claim_yd_108_4_opening_alignment_condition` | `YD 108:4` | The hot-bread/open-barrel prohibition applies when the bread is opposite the barrel opening. | opening_alignment_limitation | no |
| `claim_yd_108_4_cold_bread_open_barrel_permitted` | `YD 108:4` | Cold bread over an open idolatrous-wine barrel is permitted. | cold_bread_open_barrel_permission | no |
| `claim_yd_108_4_hot_bread_sealed_barrel_permitted` | `YD 108:4` | Hot ordinary bread over a sealed idolatrous-wine barrel is permitted. | hot_bread_sealed_barrel_permission | no |
| `claim_yd_108_4_hot_barley_bread_sealed_barrel_forbidden` | `YD 108:4` | Hot barley bread over an idolatrous-wine barrel is forbidden even when the barrel is sealed. | hot_barley_bread_sealed_barrel_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_4.xlog`
- `xlog/scenarios/smicha86/u07/yd_108/seif_4/*.xlog`
- `xlog/evidence/smicha86/u07/yd_108/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Hot/open/opposite prohibition, Rema opening-alignment limitation, cold/open permission, hot/sealed ordinary permission, and hot/barley/sealed prohibition produce encoded outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Open barrel without bread state, hot bread without wine barrel, hot/open bread not opposite the opening, and cold sealed barley do not trigger slice outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates hot/open/opposite, cold/open, hot/sealed ordinary, and hot/sealed barley boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records hot-versus-cold open-barrel tension and the barley exception to the hot-sealed permission. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, exception facts, and conflict facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_4/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u07/yd_108/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_4/explain/*.json`
- Regression evidence: 114 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u07/yd_108/seif_4/regression/`
- Regression summary: `xlog/evidence/smicha86/u07/yd_108/seif_4/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The hot bread/open idolatrous-wine barrel prohibition is faithful.
- [ ] The opening-alignment limitation is faithful.
- [ ] The cold bread/open barrel permission is faithful.
- [ ] The hot ordinary bread/sealed barrel permission is faithful.
- [ ] The hot barley bread/sealed barrel prohibition is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u07_s108_seif_4"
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
