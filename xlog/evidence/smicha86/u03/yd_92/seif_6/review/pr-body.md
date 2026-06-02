# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u03_s92_seif_6`
- Branch: `encode/smicha86/u03/yd-92/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u03/yd_92/seif_6/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 92:6` after linked major-commentary and source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires final machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain Expansion

- Selected linked refs fetched: 44
- Skipped linked refs: 1
- Source claims: 53
- Supports: 55
- Source-chain artifact coverage claims: 44
- Source module: `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_6_sources.xlog`
- Selection ledger: `xlog/evidence/smicha86/u03/yd_92/seif_6/linked-source-selection.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u03/yd_92/seif_6/second-pass-outcomes.yaml`

Selected sources include direct Taz/Turei Zahav, Shakh/Siftei Kohen, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Rabbi Akiva Eiger, Bach, and Arukh HaShulchan cross-siman refs. Modern Peninei Halakhah was logged as skipped in `linked-source-selection.yaml`.

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_92_6_custom_forbids_above_sauce_non_fire_side` | `YD 92:6` | Custom forbids a small drop on the pot wall above the sauce level on the side away from the fire. | custom_rule | no |
| `claim_yd_92_6_small_drop_fire_side_permits_food_and_pot` | `YD 92:6` | A small drop on the fire side is burned and dried by the fire, permitting the case and the pot. | exception | no |
| `claim_yd_92_6_large_amount_requires_opposite_sauce_and_sixty` | `YD 92:6` | A large milk amount is not permitted even on the fire side unless it is opposite the sauce and there is sixty. | boundary | no |
| `claim_yd_92_6_rema_pot_forbidden_and_immediate_pour` | `YD 92:6` | Rema says the pot is forbidden even when the food has sixty, and the food should be poured immediately from the other side. | gloss | no |
| `claim_yd_92_6_rema_second_cooking_same_law` | `YD 92:6` | Rema says later cooking in that pot follows the same law as the first time. | recurrence | no |
| `claim_yd_92_6_taz_shakh_gra_custom_scope_chain` | `Taz 92:20; Shakh 92:24-25; Gra 92:29` | Commentaries preserve the non-fire-side custom scope, old-pot concern, and cooling boundary. | source_chain | no |
| `claim_yd_92_6_taz_pm_fire_side_current_fire_boundary` | `Taz 92:21; Peri Megadim MZ 92:21; Gra 92:30` | The fire-side small-drop exception applies only while the pot is still at the fire. | source_chain | no |
| `claim_yd_92_6_shakh_gra_rema_pot_immediate_pour_rationale` | `Shakh 92:27-28; Gra 92:31-32; Peri Megadim SD 92:27-28` | Rema's pot-forbidden and immediate-pour instruction is grounded in residual wall absorption and gradual emission concern. | source_chain | no |
| `claim_yd_92_6_shakh_gra_rae_second_cooking_boundary` | `Shakh 92:27; Gra 92:33; Rabbi Akiva Eiger 92:16` | The second-cooking rule is bounded by uncertainty over how much absorbed drop remains in the pot wall. | source_chain | no |

## XLOG Encoding Summary

Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_6.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_92/smicha86_u03_s92_seif_6_sources.xlog`
- `xlog/scenarios/smicha86/u03/yd_92/seif_6/*.xlog`
- `xlog/evidence/smicha86/u03/yd_92/seif_6/**`

The main module contains law rules and source-chain normative outcomes. The source module contains fetched `source_ref`, `source_claim`, and `supports_claim` facts. The 44 artifact-level source-chain claims prove that every selected linked source is represented in XLOG provenance; they do not add independent legal semantics.

## Validation Scenarios

| Scenario | Purpose | Output rows | Status | Run evidence |
| --- | --- | ---: | --- | --- |
| positive | Custom forbids the small non-fire-side, above-sauce wall drop. | 1 | pass | `transcripts/positive.run.txt` |
| negative | Fire-side small drop permits the case and the pot, and rejects the non-fire-side forbidden outcome. | 2 | pass | `transcripts/negative.run.txt` |
| boundary | Large-amount sauce/sixty boundary, Rema pot status, immediate pouring, later cooking, and source-chain boundaries. | 9 | pass | `transcripts/boundary.run.txt` |
| conflict | Confirms no unsupported conflict rows are emitted. | 0 | pass | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and rule-support facts are queryable from the source module. | 153 | pass | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u03/yd_92/seif_6/validation-report.md`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u03_s92_seif_6 --evidence-dir xlog/evidence/smicha86/u03/yd_92/seif_6 --scenario-dir xlog/scenarios/smicha86/u03/yd_92/seif_6 --module-path xlog/programs --memory-mb 16`
- `xlog run` transcripts: `xlog/evidence/smicha86/u03/yd_92/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u03/yd_92/seif_6/explain/*.json`
- Regression evidence: 38 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u03/yd_92/seif_6/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u03/yd_92/seif_6/evidence-manifest.yaml`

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
  slice_id: "smicha86_u03_s92_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- `approved`
- `changes_requested`
- `domain_escalation_required`
