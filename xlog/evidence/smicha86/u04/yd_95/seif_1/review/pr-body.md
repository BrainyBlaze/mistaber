# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_1`
- Branch: `encode/smicha86/u04/yd-95/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 95:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 95:1` | `xlog/evidence/smicha86/u04/yd_95/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | all `claim_yd_95_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 95:1` | `xlog/evidence/smicha86/u04/yd_95/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 95:1` | `xlog/evidence/smicha86/u04/yd_95/seif_1/sources/seif-links.json` | Commentary and link inventory | same |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_95_1_fish_cooked_in_clean_meat_pot_permitted_with_kutach` | `YD 95:1` | Fish cooked in a well-washed meat pot with no attached fat may be eaten with kutach. | clean_meat_pot_cooked_fish_kutach_permission | no |
| `claim_yd_95_1_fish_roasted_in_clean_meat_pot_permitted_with_kutach` | `YD 95:1` | Fish roasted in a well-washed meat pot with no attached fat may be eaten with kutach. | clean_meat_pot_roasted_fish_kutach_permission | no |
| `claim_yd_95_1_clean_meat_pot_permission_due_to_nat_bar_nat_deheteira` | `YD 95:1` | The clean-pot permission is because the absorbed meat taste is secondary transfer of permitted taste. | nat_bar_nat_deheteira_rationale | no |
| `claim_yd_95_1_unclean_meat_pot_residue_over_sixty_forbidden_with_kutach` | `YD 95:1` | If the pot was not well washed and attached substance is more than one-sixtieth against the fish, the fish may not be eaten with kutach. | unclean_meat_pot_residue_over_sixty_kutach_prohibition | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_1.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Clean meat-pot cooked fish emits permission to eat with kutach. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Unclean meat-pot fish with residue over one-sixtieth emits the forbidden-with-kutach outcome, not the clean-pot permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Clean meat-pot roasted fish emits permission to eat with kutach. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The clean-pot permission and unclean-residue prohibition are condition-distinguished, not authority conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_1/explain/*.json`
- Regression evidence: 52 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_95/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s95_seif_1"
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
