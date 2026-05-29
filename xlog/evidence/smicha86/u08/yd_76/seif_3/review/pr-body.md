# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_3`
- Branch: `encode/smicha86/u08/yd-76/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_76_3_*` ids |
| `Shulchan Arukh, Yoreh De'ah 76:3` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 76:3` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_76_3_uncut_poultry_jugulars_forbidden_even_roasted` | `YD 76:3` | Mechaber forbids poultry whose jugular veins were not cut at slaughter, even roasted, until the cutting remedy is done. | uncut_poultry_jugulars_forbidden_even_roasted | no |
| `claim_yd_76_3_uncut_poultry_jugulars_cut_limb_by_limb_roast` | `YD 76:3` | Cutting limb by limb and roasting is the remedy for poultry whose jugular veins were not cut at slaughter. | cut_limb_by_limb_roast_remedy | no |
| `claim_yd_76_3_raw_meat_requires_cutting_and_salting` | `YD 76:3` | Raw eating is forbidden until the meat is cut and salted. | raw_eating_cut_and_salt_requirement | no |
| `claim_yd_76_3_blood_veins_removed_raw_without_salting` | `YD 76:3` | Removing blood-veins permits raw eating even without salting. | blood_veins_removed_raw_unsalted_permission | no |
| `claim_yd_76_3_blood_veins_removed_roasted_even_whole` | `YD 76:3` | Removing blood-veins permits roasting even whole. | blood_veins_removed_whole_roast_permission | no |
| `claim_yd_76_3_stringent_whole_roast_requires_jugulars_and_majority_simanim` | `YD 76:3` | A stringent opinion requires cutting the jugular veins and most of both simanim before eating a whole roast. | stringent_whole_roast_cut_requirement | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_3.xlog`
- `xlog/scenarios/smicha86/u08/yd_76/seif_3/*.xlog`
- `xlog/evidence/smicha86/u08/yd_76/seif_3/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_3.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies uncut-jugular poultry prohibition, cut-limb remedy, raw cut-and-salt permission, blood-vein-removal permissions, and stringent full-cut permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies underspecified or normal cases do not trigger watched seif 3 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies raw uncut unsalted prohibition, stringent missing-cut prohibition, blood-vein-removal raw boundary, and cut-limb remedy. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts for raw-eating, vein-removal, and stringent whole-roast boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_76/seif_3/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_76/seif_3/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_76/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_76/seif_3/explain/*.json`
- Scenario result rows: positive 6, negative 0, boundary 4, conflict 5, provenance 20.
- Runtime note: `xlog/evidence/smicha86/u08/yd_76/seif_3/runtime-note.yaml`
- Prior-slice regression is deferred under current host CPU contention and is not claimed as pass evidence: `xlog/evidence/smicha86/u08/yd_76/seif_3/regression-deferred.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_76/seif_3/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The uncut-jugular poultry prohibition is faithful.
- [ ] The cut-limb-by-limb roasting remedy is faithful.
- [ ] The raw eating cut-and-salt requirement is faithful.
- [ ] The blood-vein-removal raw and roast permissions are faithful.
- [ ] The recorded stringent whole-roast boundary is represented correctly.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s76_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
