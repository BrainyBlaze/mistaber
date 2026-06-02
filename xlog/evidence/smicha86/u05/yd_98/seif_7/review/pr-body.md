# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u05_s98_seif_7`
- Branch: `encode/smicha86/u05/yd-98/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u05/yd_98/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 98:7` together with the selected commentary/upstream source chain.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source set | MCP evidence | Used for |
| --- | --- | --- |
| Direct seif: `Shulchan Arukh, Yoreh De'ah 98:7` | `sources/seif-text.json`, `sources/seif-translations.json` | direct `claim_yd_98_7_*` claims |
| Linked source chain: 18 direct linked refs | `linked-source-selection.yaml`, `sources/linked/*.json` | commentary, Talmudic, codifier, cross-reference, and super-commentary claims |
| Upstream Tur/Beit Yosef YD 98 | `sources/upstream/*.json` | egg-size rationale, general-dish sixty boundary, dry-mixture deferral |

Selected source-chain refs: 20. Skipped refs: 0. Direct HTTP source retrieval: 0.

## Second-Pass Legal Claims
| Claim id | Summary | Encoding role |
| --- | --- | --- |
| `claim_yd_98_7_egg_with_chick_requires_sixty_one_measure` | Chick egg cooked with other eggs requires sixty-one against emitted taste. | direct rule, refined |
| `claim_yd_98_7_egg_with_blood_drop_requires_sixty_one_measure` | Blood-drop egg cooked with other eggs requires sixty-one against emitted taste. | direct rule, refined |
| `claim_yd_98_7_sixty_one_measure_nullifies_emission` | Sixty-one nullifies the forbidden egg emission. | direct threshold, refined |
| `claim_yd_98_7_less_than_sixty_one_measure_insufficient` | Less than sixty-one is insufficient. | direct boundary, refined |
| `claim_yd_98_7_source_chain_yd86_cross_reference` | YD 98:7 is scoped through YD 86:5 egg-mixture rules. | source-chain scope |
| `claim_yd_98_7_source_chain_talmud_sixty_one_basis` | Chullin/Rambam distinguish sixty as prohibited and sixty-one as permitted. | Talmudic basis |
| `claim_yd_98_7_source_chain_emission_not_self` | The seif nullifies emission, not the unrecognized forbidden egg itself. | self-nullification boundary |
| `claim_yd_98_7_source_chain_egg_size_extra_measure` | The extra egg accounts for varying egg sizes. | source-chain rationale |
| `claim_yd_98_7_source_chain_general_dish_sixty_suffices` | Under the Mechaber/egg-size view, a general permitted dish needs sixty. | dish boundary |
| `claim_yd_98_7_source_chain_dry_mixture_deferred` | Dry mixture is deferred to the later dry-mixture siman. | scope boundary |
| `claim_yd_98_7_source_chain_stricter_dish_requires_sixty_one` | Stricter creature-status view requires sixty-one even in a dish. | disputed stricter view |
| `claim_yd_98_7_source_chain_practical_egg_handling` | Semag supplies linked practical egg-handling background. | provenance/background |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_98/smicha86_u05_s98_seif_7.xlog`
- `xlog/scenarios/smicha86/u05/yd_98/seif_7/*.xlog`
- `xlog/evidence/smicha86/u05/yd_98/seif_7/**`
- `xlog/tools/run_xlog_slice_validation.py`

The second pass adds source-chain authority worlds and preserves existing ontology predicates. It now records the real source-chain conflict between the Mechaber/egg-size sixty-in-dish view and the stricter creature-status sixty-one-in-dish view.

## Validation Scenarios
| Scenario | Output rows | Purpose |
| --- | ---: | --- |
| positive | 6 | Direct sixty-one outcomes plus egg-size rationale. |
| negative | 0 | Plain egg and non-cooked-with-other-eggs cases do not fire. |
| boundary | 10 | Exact sixty-one, sixty-only insufficiency, self-nullification, general-dish sixty, dry deferral, stricter dish view. |
| conflict | 2 | Dish-threshold authority dispute is explicit. |
| provenance | 24 | Direct and source-chain source claims plus support edges are queryable. |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_7/validation-report.md`
- QA run: `xlog/evidence/smicha86/u05/yd_98/seif_7/qa-run.yaml`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u05/yd_98/seif_7/second-pass-outcomes.yaml`
- Source-chain selection: `xlog/evidence/smicha86/u05/yd_98/seif_7/linked-source-selection.yaml`
- `xlog run` transcripts: `xlog/evidence/smicha86/u05/yd_98/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u05/yd_98/seif_7/explain/*.json`

Machine status: `pass`. Human review gate: `ready`.

## Reviewer Checklist
- [ ] Direct and source-chain refs are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited sources.
- [ ] XLOG rules encode the direct claims and second-pass boundaries without adding unsupported assumptions.
- [ ] The general-dish sixty vs stricter sixty-one dispute is represented faithfully.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u05_s98_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
