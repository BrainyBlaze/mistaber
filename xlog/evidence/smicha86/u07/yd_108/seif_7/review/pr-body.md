# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u07_s108_seif_7`
- Branch: `encode/smicha86/u07/yd-108/seif-7-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u07/yd_108/seif_7/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/212

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 108:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 108` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 108 |
| `Shulchan Arukh, Yoreh De'ah 108:7` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all `claim_yd_108_7_*` ids |
| `Shulchan Arukh, Yoreh De'ah 108:7` | `xlog/evidence/smicha86/u07/yd_108/seif_7/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary for claim splitting | claim comprehension note |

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
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_108/smicha86_u07_s108_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching idolatry, kilayim-hakerem, and orlah aromatic-smell cases produce encoded prohibitions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Ordinary aromatics and incomplete prohibited-source or smell-use conditions produce no YD 108:7 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates the three prohibited aromatic-source categories while requiring smelling use. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Proves the slice introduces no dispute or tension facts because the source states a uniform prohibition. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u07/yd_108/seif_7/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u07/yd_108/seif_7/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u07/yd_108/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u07/yd_108/seif_7/explain/*.json`
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u07/yd_108/seif_7/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The idolatry aromatics smell prohibition is faithful.
- [ ] The kilayim-hakerem aromatics smell prohibition is faithful.
- [ ] The orlah aromatics smell prohibition is faithful.
- [ ] The no-conflict modeling choice is faithful to the uniform source statement.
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
- `changes_requested`
- `domain_escalation_required`
