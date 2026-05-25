# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_4`
- Branch: `encode/smicha86/u02/yd-105/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:4` | `xlog/evidence/smicha86/u02/yd_105/seif_4/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_4_gravy_spreads_forbids_whole_stew`, `claim_yd_105_4_roast_contact_requires_netilah`, `claim_yd_105_4_roasted_thigh_with_gid_netilah`, `claim_yd_105_4_roasted_forbidden_with_permitted_netilah`, `claim_yd_105_4_outside_gravy_no_stir_no_cover_netilah`, `claim_yd_105_4_rashi_full_in_gravy_forbids_whole`, `claim_yd_105_4_ri_partial_in_gravy_forbids_whole`, `claim_yd_105_4_outside_gravy_stirred_or_covered_forbids_whole` |
| `Shulchan Arukh, Yoreh De'ah 105:4` | `xlog/evidence/smicha86/u02/yd_105/seif_4/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:4` | `xlog/evidence/smicha86/u02/yd_105/seif_4/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_4_gravy_spreads_forbids_whole_stew` | `YD 105:4` | Gravy carries forbidden emission through cooked liquid food and forbids the whole dish. | rule | no |
| `claim_yd_105_4_roast_contact_requires_netilah` | `YD 105:4` | Forbidden food on roasted food by the fire forbids only netilah. | boundary | no |
| `claim_yd_105_4_roasted_thigh_with_gid_netilah` | `YD 105:4` | A thigh roasted with its sinew requires netilah around the sinew. | example rule | no |
| `claim_yd_105_4_roasted_forbidden_with_permitted_netilah` | `YD 105:4` | Roasted forbidden/permitted pieces touching require netilah at the contact place. | example rule | no |
| `claim_yd_105_4_outside_gravy_no_stir_no_cover_netilah` | `YD 105:4` | A piece outside gravy with no stirring or cover requires only netilah. | boundary | no |
| `claim_yd_105_4_rashi_full_in_gravy_forbids_whole` | `YD 105:4` | Rashi's threshold requires whole-piece presence in gravy for whole prohibition. | authority threshold | no |
| `claim_yd_105_4_ri_partial_in_gravy_forbids_whole` | `YD 105:4` | Ri's threshold treats even partial presence in gravy as whole prohibition. | authority threshold | no |
| `claim_yd_105_4_outside_gravy_stirred_or_covered_forbids_whole` | `YD 105:4` | If the pot was stirred or covered, gravy spreads taste through the whole even when the piece is outside gravy. | rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_4.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_4/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_4/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_4/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cooked liquid/gravy spreads forbidden taste through the dish, and Rashi's fully-in-gravy threshold forbids the whole. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Dry roast contact and outside-gravy/no-agitation cases require netilah rather than whole prohibition. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Roasted sinew, roasted piece contact, and stirred/covered outside-gravy boundaries produce distinct removal or whole-prohibition outcomes. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rashi and Ri gravy-threshold positions are represented as authority divergence. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_4/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_4/regression/yd_105_seif_3/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_4"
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
