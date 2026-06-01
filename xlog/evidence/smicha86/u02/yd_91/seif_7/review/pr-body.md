# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_7`
- Branch: `encode/smicha86/u02/yd-91/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:7` after linked source-chain expansion.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 41
- Skipped linked sources: 1
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_7/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_7/source-fetch-log.yaml`

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_7_raw_meat_salt_degree_distinction` | boundary | The distinction between food edible because of its salt and food inedible because of its salt applies to raw meat. |
| `claim_yd_91_7_hot_roast_into_salted_food_kelipah` | rule | Hot roasted meat that fell into salted food requires peeling even when the salted food remains edible because of its salt. |
| `claim_yd_91_7_hot_roast_cracks_spices_entirely_forbidden` | rule | If the hot roasted meat has cracks or is spiced, it is entirely forbidden. |
| `claim_yd_91_7_rema_baked_cooked_extension` | rule | Rema extends the same kelipah/cracks/spices law to baked and cooked foods. |
| `claim_yd_91_7_rema_cold_stringency_without_great_loss` | boundary | Rema records an opinion applying the same law even when the foods are cold, and says to follow it when there is no great loss. |
| `claim_yd_91_7_talmud_rambam_roast_kutach_origin` | upstream_source | The upstream sources state that raw meat may be rinsed, roast requires peeling, and cracks or spices make the whole item forbidden. |
| `claim_yd_91_7_hot_into_cold_kelipah_mechanics` | mechanism | Commentaries explain that hot roast falling into cold milk is treated as hot-into-cold: the lower cold medium cools it locally, so peeling suffices. |
| `claim_yd_91_7_cracks_spices_no_sixty_caveat` | scope_caveat | When cracks or spices draw in the milk, the absorption is uneven and gathered in places, so sixty against the absorbed milk does not reliably permit the whole roast. |
| `claim_yd_91_7_baked_cooked_softness_boundary` | boundary | The cold-stringency view rests on roasted, baked, or cooked foods being softened and absorbent; Kaf HaChayim limits cooked status to at least ben-derusai cooking. |
| `claim_yd_91_7_milk_target_remains_permitted_boundary` | boundary | Even where the roast, baked, or cooked item is forbidden, the cold milk remains permitted when the milk was not salted. |
| `claim_yd_91_7_hot_milk_lower_gavar_boundary` | boundary | If the milk or lower liquid is hot, the case is not merely hot-into-cold kelipah; the lower hot medium prevails and the case is stricter. |
| `claim_yd_91_7_great_loss_two_leniencies_boundary` | caveat | Although great loss can allow reliance on the first opinion in some cold-roast cases, the commentaries caution not to combine the great-loss leniency with the separate leniency about roast-level salting. |
| `claim_yd_91_7_pickled_as_cooked_question` | open_boundary | Later authorities leave room to question whether meat pickled for twenty-four hours is treated like cooked for this rule. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_7_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_7/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_7/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/conflict/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | hot roast into salted edible food with upstream grounding | `transcripts/positive.run.txt` |
| negative | raw meat remains the salt-degree boundary case | `transcripts/negative.run.txt` |
| boundary | cracks/spices, baked/cooked, cold, hot milk, and pickled boundaries | `transcripts/boundary.run.txt` |
| conflict | great-loss and cracks/spices caveats limiting simpler kelipah outcomes | `transcripts/conflict.run.txt` |
| provenance | selected source-chain claims and support facts are isolated in the source module | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_7/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_7/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_7/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_7"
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
