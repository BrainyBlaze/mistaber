# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u03_s92_seif_5`
- Branch: `encode/smicha86/u03/yd-92/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:5` with its linked major commentaries and source-chain boundaries.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain Expansion
- Selected linked refs fetched: 65
- Skipped linked refs: 2
- Source claims: 8
- Rule supports: 10
- Source module: `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_5_sources.xlog`
- Selection ledger: `xlog/evidence/smicha86/u03/yd_92/seif_5/linked-source-selection.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u03/yd_92/seif_5/second-pass-outcomes.yaml`

Selected sources include direct Taz, Shakh/Siftei Kohen, Yad Avraham, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Peri Megadim, Kereti/Peleti, Rabbi Akiva Eiger, Mateh Yehonatan, Shulchan Arukh 94/98, Arukh HaShulchan, and closely linked Ba'er Hetev/Kaf HaChayim/Peleti cross-siman refs. Later responsa and modern Peninei Halakhah were logged as skipped in `linked-source-selection.yaml`.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_5_drop_outside_opposite_food_sixty_against_drop` | `YD 92:5` | A milk drop outside the pot opposite the food spreads inward and needs only sixty against the drop. | rule | no |
| `claim_yd_92_5_empty_wall_old_pot_wall_forbidden_and_food_forbidden_if_poured` | `YD 92:5` | In an old pot, a drop on an empty wall area can forbid that wall spot, and hot food poured through it becomes forbidden. | boundary | no |
| `claim_yd_92_5_empty_wall_old_pot_cooling_remedy` | `YD 92:5` | The remedy for the old-pot empty-wall case is to leave the pot in place and not touch it until cool. | remedy | no |
| `claim_yd_92_5_rema_new_pot_only_sixty_against_drop` | `YD 92:5` | Rema limits the old-pot stringency and says a new pot needs only sixty against the milk drop. | exception | no |
| `claim_yd_92_5_shakh_gra_outer_drop_uncertainty_chain` | `Shakh 92:18; Gra 92:26; Taz 92:17` | Commentaries frame the opposite-food rule through vessel-wall spread uncertainty and food permission with sixty either way. | source_chain | no |
| `claim_yd_92_5_taz_food_vs_pot_boundary_chain` | `Taz 92:17, 92:19` | Taz separates food permission from unrestricted pot-wall permission and preserves pouring/moving boundaries. | source_chain | no |
| `claim_yd_92_5_commentaries_empty_wall_old_pot_boundary` | `Taz/Shakh/Gra/Kereti/Peleti on YD 92:5` | Direct commentaries preserve the old-pot empty-wall concern and cooling/no-touching/no-pouring boundary. | source_chain | no |
| `claim_yd_92_5_shakh_gra_new_pot_cross_ref_boundary` | `Shakh 92:22; Gra 92:28; SA 94/98` | Rema's new-pot exception is bounded by cross-reference to spoon and old/new vessel absorbed-taste rules. | source_chain | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_5.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_5_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_5/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_5/**`
- `xlog/goal-ledger.yaml`

The main module contains law rules and source-chain normative outcomes. The source module contains fetched `source_ref`, `source_claim`, and `supports_claim` facts. The scenario files encode expected behavior with XLOG constraints; the validator records real `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Opposite-food outside drop spreads inward and needs sixty against the drop. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Old-pot empty-wall hot-pour case forbids the wall spot and food poured through it. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Old-pot cooling remedy, Rema new-pot exception, and source-chain boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and rule-support facts are queryable from the source module. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_5/explain/*.json`
- Regression evidence: 37 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_5/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_5/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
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
