# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_4`
- Branch: `encode/smicha86/u08/yd-69/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_69_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 69:4` | `xlog/evidence/smicha86/u08/yd_69/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 69:4` | `xlog/evidence/smicha86/u08/yd_69/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_4_salt_entire_surface` | `YD 69:4` | Mechaber requires salting the whole surface without an unsalted place. | salt_coverage_requirement | no |
| `claim_yd_69_4_salt_until_inedible_no_extra` | `YD 69:4` | Mechaber requires enough salt to render the meat inedible at that salt level, but no excess beyond that. | salt_quantity_requirement_and_limit | no |
| `claim_yd_69_4_two_sides_and_poultry_inside` | `YD 69:4` | Mechaber requires meat to be salted on both sides and poultry to be salted inside. | two_sides_and_poultry_inside_requirement | no |
| `claim_yd_69_4_mechaber_one_side_permitted_bedieved` | `YD 69:4` | Mechaber permits inside-only, outside-only, or one-sided salting after the fact. | one_side_bedieved_permission | no |
| `claim_yd_69_4_rema_one_side_forbidden_by_custom` | `YD 69:4` | Rema records the custom to forbid one-sided or incomplete-side salting even after the fact. | rema_strict_custom | no |
| `claim_yd_69_4_rema_need_permits_incomplete_salting` | `YD 69:4` | Rema permits relying on incomplete-side salting where there is need. | need_exception | no |
| `claim_yd_69_4_rema_uncooked_not_cooked_as_is` | `YD 69:4` | Rema limits the after-the-fact discussion to already-cooked meat and forbids cooking uncooked one-sided meat as is. | uncooked_as_is_prohibition | no |
| `claim_yd_69_4_rema_within_twelve_resalt_second_side` | `YD 69:4` | Rema requires salting the unsalted side before cooking when still within twelve hours. | within_twelve_hour_repair | no |
| `claim_yd_69_4_rema_after_twelve_roast` | `YD 69:4` | Rema requires roasting after twelve hours and explains that fire draws out blood and prevents absorption by the salted side. | after_twelve_hour_roasting_repair | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `exception_to`, `conflict`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Complete surface salting, inedible salt amount, two-sided piece salting, poultry inside salting, Mechaber after-the-fact permission, Rema need exception, within-twelve-hour repair, and after-twelve-hour roasting repair. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Missing coverage, insufficient salt amount, non-meat, one-sided case outside the salting context, and uncooked one-sided case without cook-as-is or timing do not trigger this slice. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates no-extra salt, already-cooked no-need, already-cooked need, and uncooked cook-as-is boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Captures Mechaber versus Rema custom, Rema need exception, within-twelve repair exception, and after-twelve roasting exception. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_4/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_69/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_4/explain/*.json`
- Regression evidence: 123 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_69/seif_4/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_69/seif_4/regression-summary.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_4/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The whole-surface salting requirement is faithful.
- [ ] The salt-amount requirement and no-extra-salt limit are faithful.
- [ ] The two-sided salting and poultry-inside salting requirements are faithful.
- [ ] The Mechaber after-the-fact permission for incomplete-side salting is faithful.
- [ ] The Rema custom to forbid incomplete-side salting is faithful.
- [ ] The Rema need exception is faithful.
- [ ] The Rema uncooked-as-is prohibition is faithful.
- [ ] The within-twelve-hour second-side salting repair is faithful.
- [ ] The after-twelve-hour roasting repair and fire-draws-blood rationale are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u08_s69_seif_4"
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
