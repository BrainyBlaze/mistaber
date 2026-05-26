# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_5`
- Branch: `encode/smicha86/u03/yd-92/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 92:5` | `xlog/evidence/smicha86/u03/yd_92/seif_5/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_92_5_drop_outside_opposite_food_sixty_against_drop`, `claim_yd_92_5_empty_wall_old_pot_wall_forbidden_and_food_forbidden_if_poured`, `claim_yd_92_5_empty_wall_old_pot_cooling_remedy`, `claim_yd_92_5_rema_new_pot_only_sixty_against_drop` |
| `Shulchan Arukh, Yoreh De'ah 92:5` | `xlog/evidence/smicha86/u03/yd_92/seif_5/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 92:5` | `xlog/evidence/smicha86/u03/yd_92/seif_5/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_5_drop_outside_opposite_food_sixty_against_drop` | `YD 92:5` | A milk drop outside the pot opposite the food spreads inward and needs only sixty against the drop. | rule | no |
| `claim_yd_92_5_empty_wall_old_pot_wall_forbidden_and_food_forbidden_if_poured` | `YD 92:5` | In an old pot, a drop on an empty wall area can forbid that wall spot, and hot food poured through it becomes forbidden. | boundary | no |
| `claim_yd_92_5_empty_wall_old_pot_cooling_remedy` | `YD 92:5` | The remedy for the old-pot empty-wall case is to leave the pot in place and not touch it until cool. | remedy | no |
| `claim_yd_92_5_rema_new_pot_only_sixty_against_drop` | `YD 92:5` | Rema limits the old-pot stringency and says a new pot needs only sixty against the milk drop. | exception | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_5.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_5/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_5/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_5.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Opposite-food outside drop spreads inward and needs sixty against the drop. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Old-pot empty-wall hot-pour case forbids the wall spot and food poured through it. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Old-pot cooling remedy and Rema new-pot exception. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_5/explain/*.json`
- Regression evidence: 37 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_5"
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
