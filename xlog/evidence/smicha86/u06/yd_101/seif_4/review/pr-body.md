# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u06_s101_seif_4`
- Branch: `encode/smicha86/u06/yd-101/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u06/yd_101/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 101:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 101` | `xlog/evidence/smicha86/u06/yd_101/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_101_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 101:4` | `xlog/evidence/smicha86/u06/yd_101/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 101:4` | `xlog/evidence/smicha86/u06/yd_101/seif_4/sources/seif-translations.json` | English translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_101_4_small_intestine_fat_not_presentable` | `YD 101:4` | Mechaber treats small-intestine fat as lacking presentable-piece status. | small_intestine_fat_exclusion | no |
| `claim_yd_101_4_rema_goose_fat_skin_presentable_not_nullified` | `YD 101:4` | Rema treats goose-fat skin as presentable and therefore not nullified. | rema_goose_fat_skin_exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_4.xlog`
- `xlog/scenarios/smicha86/u06/yd_101/seif_4/*.xlog`
- `xlog/evidence/smicha86/u06/yd_101/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_101/smicha86_u06_s101_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Small-intestine fat produces the Mechaber non-presentability outcome; goose-fat skin produces the Rema presentable non-nullification outcome. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Generic fat and goose fat without the source-backed skin category produce no YD 101:4 outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Goose small-intestine fat without skin follows the explicit small-intestine-fat exclusion and does not receive the Rema goose-fat-skin outcome. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The Rema gloss is recorded as an `exception_to` relation, not a fabricated direct conflict. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims, support links, and the exception relation are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u06/yd_101/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u06/yd_101/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u06/yd_101/seif_4/explain/*.json`
- Regression evidence: 90 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u06/yd_101/seif_4/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u06/yd_101/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u06_s101_seif_4"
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
