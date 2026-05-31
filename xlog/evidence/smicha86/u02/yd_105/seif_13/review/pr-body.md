# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s105_seif_13`
- Branch: `encode/smicha86/u02/yd-105/seif-13`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_105/seif_13/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 105:13` after commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and copied source text were not used.

## Second-Pass Source Chain
- Selected linked sources: 25
- Skipped linked sources: 1 (`Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 96:49:1`, off-siman quoting link)
- Selection ledger: `xlog/evidence/smicha86/u02/yd_105/seif_13/linked-source-selection.yaml`
- Fetch ledger: `xlog/evidence/smicha86/u02/yd_105/seif_13/source-fetch-log.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_105/seif_13/second-pass-outcomes.yaml`

The expanded chain includes Taz, Yad Avraham, Shakh/Siftei Kohen, Shulchan Arukh YD 95, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, and Rabbi Akiva Eiger. Rambam, Mishnah, Torah, Tur, or Talmud sources are in scope when relevant, but no such direct upstream ref was selected for this seif's fetched linked chain.

## What Changed In The Second Pass
- Preserved and refined the salt/spice-in-meat-bowl permission with clean/no-attached-issur and sharp-spice rationale boundaries.
- Split the dry forbidden-vessel rule into dry non-absorption, lchatchila dry-food permission, clean-vessel presumption, and attached-issur boundary outcomes.
- Added a moist/liquid boundary review outcome from Pitchei Teshuva/Rabbi Akiva Eiger rather than broadening the dry-food permission.
- Kept linked source-chain provenance in `smicha86_u02_s105_seif_13_sources.xlog` so normative runtime scenarios stay bounded.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_105_13_salt_spice_meat_bowl_to_milk_permitted` | `YD 105:13` | Salt/spices in a clean meat bowl may be placed into milk when no attached issur is present. | rule | no |
| `claim_yd_105_13_dry_food_clean_issur_vessel_no_absorption` | `YD 105:13` | Dry food in a clean forbidden vessel is permitted and does not absorb from the vessel. | extension | no |
| `claim_yd_105_13_lchatchila_stringency_praiseworthy` | `YD 105:13` | Optional lchatchila stringency is praiseworthy, not a prohibition. | authority_custom | no |
| `claim_yd_105_13_salting_does_not_extract_vessel_absorption` | linked Shakh/Gra/Ba'er Hetev/Pitchei Teshuva/Rabbi Akiva Eiger | Salting does not extract absorbed taste from vessels. | rationale | no |
| `claim_yd_105_13_sharp_spice_not_nat_bar_nat` | linked Shakh/Ba'er Hetev/Gra/YD 95 | Sharp salt/spice is not encoded as a generic nat-bar-nat case. | rationale | no |
| `claim_yd_105_13_dry_issur_vessel_lchatchila_permitted` | linked Yad Avraham/Shakh/Gra/Kaf HaChayim | Completely dry food may be placed in a clean forbidden vessel lchatchila. | lchatchila_refinement | no |
| `claim_yd_105_13_clean_vessel_presumption` | linked Shakh/Kaf HaChayim/Pri Megadim | An unspecified vessel is presumed clean absent attached issur. | boundary | no |
| `claim_yd_105_13_attached_issur_boundary` | linked Gra/Rema wording | Attached issur blocks the clean-vessel permission. | boundary | no |
| `claim_yd_105_13_moist_liquid_boundary_review` | linked Pitchei Teshuva/Rabbi Akiva Eiger | Moist/liquid cases are not covered by the dry-food lchatchila permission. | boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_105/smicha86_u02_s105_seif_13_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_105/seif_13/*.xlog`
- `xlog/evidence/smicha86/u02/yd_105/seif_13/**`
- `xlog/goal-ledger.yaml`

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Salt/spice permission plus source-chain rationale. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Attached issur and moist/liquid boundaries block broad dry-vessel permission. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Presumed-clean dry forbidden vessel receives the clean-vessel permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Lchatchila permission and optional praiseworthy stringency coexist. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Base, second-pass, and linked source-chain claims/supports are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_105/seif_13/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_105/seif_13/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_105/seif_13/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_105/seif_13/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, rationale, exception, and boundary handling are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover meaningful positive, negative, boundary, conflict, and provenance cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s105_seif_13"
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
