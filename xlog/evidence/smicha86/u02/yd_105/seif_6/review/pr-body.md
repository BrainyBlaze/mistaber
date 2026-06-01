# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_6`
- Branch: `encode/smicha86/u02/yd-105/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 105:6` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_105_6_lower_item_dominates_hot_cold_roast`, `claim_yd_105_6_hot_on_cold_requires_kelipah_only`, `claim_yd_105_6_cold_on_hot_no_sixty_forbids_all` |
| `Shulchan Arukh, Yoreh De'ah 105:6` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 105:6` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/seif-links.json` | Commentary and link inventory | same |
| `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 105:72:1` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/kaf_hachayim_on_shulchan_arukh_yoreh_deah_105_72_1.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_kaf_hachayim_on_shulchan_arukh_yoreh_deah_105_72_1` |
| `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 105:73:1` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/kaf_hachayim_on_shulchan_arukh_yoreh_deah_105_73_1.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_kaf_hachayim_on_shulchan_arukh_yoreh_deah_105_73_1` |
| `Beur HaGra on Shulchan Arukh, Yoreh De'ah 105:38` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/beur_hagra_on_shulchan_arukh_yoreh_deah_105_38.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_beur_hagra_on_shulchan_arukh_yoreh_deah_105_38` |
| `Beur HaGra on Shulchan Arukh, Yoreh De'ah 105:39` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/beur_hagra_on_shulchan_arukh_yoreh_deah_105_39.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_beur_hagra_on_shulchan_arukh_yoreh_deah_105_39` |
| `Be'er HaGolah on Shulchan Arukh, Yoreh De'ah 105:20` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/beer_hagolah_on_shulchan_arukh_yoreh_deah_105_20.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_beer_hagolah_on_shulchan_arukh_yoreh_deah_105_20` |
| `Be'er HaGolah on Shulchan Arukh, Yoreh De'ah 105:21` | `xlog/evidence/smicha86/u02/yd_105/seif_6/sources/linked/beer_hagolah_on_shulchan_arukh_yoreh_deah_105_21.json` | selected linked source-chain text via Sefaria MCP | `claim_yd_105_6_beer_hagolah_on_shulchan_arukh_yoreh_deah_105_21` |

## Second-Pass Source Chain
- Linked source selection: `xlog/evidence/smicha86/u02/yd_105/seif_6/linked-source-selection.yaml`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u02/yd_105/seif_6/second-pass-outcomes.yaml`
- Selected linked sources: 6; skipped linked sources: 0
- Mandatory re-encoding status: source-chain-expanded, with source claims and provenance scenario refreshed.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_6_lower_item_dominates_hot_cold_roast` | `YD 105:6` | In roast contact involving an item that spreads, when one item is hot and one cold, the lower item dominates. | rule | no |
| `claim_yd_105_6_hot_on_cold_requires_kelipah_only` | `YD 105:6` | A hot forbidden item falling onto a cold permitted lower item forbids only kelipah. | boundary | no |
| `claim_yd_105_6_cold_on_hot_no_sixty_forbids_all` | `YD 105:6` | A cold forbidden item falling onto a hot permitted lower item forbids all if the permitted item lacks sixty against the forbidden item. | rule | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_6.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_6/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_6/**`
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

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_6.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Ontology Grounding
Grounding ledger:
- `xlog/evidence/smicha86/u02/yd_105/seif_6/grounding-ledger.yaml`

New public ontology deltas: none.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cold forbidden upper item on hot permitted lower item follows lower-hot dominance and forbids all without sixty. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Hot forbidden upper item on cold permitted lower item requires kelipah only. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Sixty separates cold-on-hot whole prohibition from the sixty boundary outcome. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The hot/cold applications are represented without introducing authority-conflict facts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_6/explain/*.json`
- Regression evidence: `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_5/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_6/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_7/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_8/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_9/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_10/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_87_seif_11/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_105_seif_1/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_105_seif_2/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_105_seif_3/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_105_seif_4/qa-run.yaml`, `xlog/evidence/smicha86/u02/yd_105/seif_6/regression/yd_105_seif_5/qa-run.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s105_seif_6"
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
