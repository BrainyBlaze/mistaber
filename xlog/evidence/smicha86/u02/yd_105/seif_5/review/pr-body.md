# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_5`
- Branch: `encode/smicha86/u02/yd-105/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:5` | `xlog/evidence/smicha86/u02/yd_105/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_5_lean_roast_netilah_only`, `claim_yd_105_5_fatty_kid_no_sixty_forbidden_all`, `claim_yd_105_5_lean_kid_less_than_sixty_netilah`, `claim_yd_105_5_lean_forbidden_with_fatty_permitted_spreads_all`, `claim_yd_105_5_spreading_item_known_place_with_sixty_requires_netilah`, `claim_yd_105_5_dry_cooked_or_baked_like_roast`, `claim_yd_105_5_custom_uncertain_fat_status_requires_sixty_and_netilah`, `claim_yd_105_5_certainly_lean_nonfat_issur_only_netilah` |
| `Shulchan Arukh, Yoreh De'ah 105:5` | `xlog/evidence/smicha86/u02/yd_105/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:5` | `xlog/evidence/smicha86/u02/yd_105/seif_5/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_5_lean_roast_netilah_only` | `YD 105:5` | The netilah-only roast rule applies to a thigh with its sinew and similar lean matter because it does not spread through the whole piece. | boundary | no |
| `claim_yd_105_5_fatty_kid_no_sixty_forbidden_all` | `YD 105:5` | A fatty kid roasted with forbidden fat is entirely forbidden without sixty because the fat spreads throughout. | rule | no |
| `claim_yd_105_5_lean_kid_less_than_sixty_netilah` | `YD 105:5` | A lean kid with forbidden fat requires only netilah even without sixty because lean-animal fat does not spread. | exception | no |
| `claim_yd_105_5_lean_forbidden_with_fatty_permitted_spreads_all` | `YD 105:5` | A lean forbidden piece roasted with a fatty permitted piece spreads prohibition through the fatty permitted piece. | rule | no |
| `claim_yd_105_5_spreading_item_known_place_with_sixty_requires_netilah` | `YD 105:5` | A spreading forbidden item falling on a known roast contact place requires netilah even where sixty exists. | boundary | no |
| `claim_yd_105_5_dry_cooked_or_baked_like_roast` | `YD 105:5` | Rema treats dry-cooked or baked food as roast. | rule | no |
| `claim_yd_105_5_custom_uncertain_fat_status_requires_sixty_and_netilah` | `YD 105:5` | Rema records the custom that uncertain fatty/lean status requires sixty, and even with sixty the contact place needs netilah. | custom/stringency | no |
| `claim_yd_105_5_certainly_lean_nonfat_issur_only_netilah` | `YD 105:5` | A certainly lean non-fatty prohibition requires only netilah. | exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_5.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_5/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_5/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `source_claim` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `supports_claim` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `authority` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `world` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `holds_in` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `item` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `exception_to` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_5/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Fatty forbidden fat spreads through a roast without sixty, and a spreading item on a known contact place still requires netilah despite sixty. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Lean or certainly non-fatty cases require netilah rather than whole prohibition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Dry-cooked and baked foods are treated like roast; uncertain fatty-status cases with sixty still require netilah. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Mechaber's certain-lean leniency and Rema's custom/stringency for uncertain fat status are represented as authority tension. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_5/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_5/regression/yd_105_seif_4/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_5"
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
