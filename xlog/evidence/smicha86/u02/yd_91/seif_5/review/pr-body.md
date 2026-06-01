# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_5`
- Branch: `encode/smicha86/u02/yd-91/seif-5`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_5/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:5` after linked source-chain expansion.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 101
- Skipped linked sources: 24
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_5/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_5/source-fetch-log.yaml`

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_5_salted_inedible_status_boundaries` | rule | Food salted so that it is inedible due to salt, like pot-salting for the salting duration, is treated as hot until rinsed; insufficient salting is treated as cold, and Rema adds one-sided salting and limited great-loss/mitzvah leniency boundaries. |
| `claim_yd_91_5_salted_contact_transfer_and_peeling` | rule | Travel-level salting remains hot even after rinsing until soaking and forbids to the extent of peeling; the salted item imparts into the unsalted without absorbing, so both salted meat and cheese require peeling at contact, while a single salted item is rinsed and the unsalted item requires peeling. |
| `claim_yd_91_5_rema_wet_dry_absorption_boundaries` | boundary | Rema says the salted permitted item with an unsalted forbidden item is permitted when the forbidden item is dry, but if the forbidden item is liquid and the permitted salted item is slightly moist, both become forbidden; a completely dry permitted item does not absorb, and dry or non-salt-moist contact is enough with rinsing. |
| `claim_yd_91_5_rema_meat_brine_hot_vessel_rules` | rule | Rema treats meat brine from salted meat, even roasting salting, as hot: it forbids cheese or a vessel, a forbidden brine vessel requires boiling-water purging, earthenware requires breaking, and a localized spot on wood or similar is scraped. |
| `claim_yd_91_5_talmud_salted_as_hot_origin` | upstream_source | The upstream sugya states that salted food is like hot only when it is not edible because of its salt; edible salted food is not treated as hot. |
| `claim_yd_91_5_rambam_salt_threshold_codification` | upstream_halakhah | Rambam codifies that salted food inedible because of salt is like hot, while food still edible as salted food is not like hot. |
| `claim_yd_91_5_salting_duration_and_blood_distinction` | boundary | The hot status depends on the kind and purpose of salting: pot-salting for meat and cheese differs from blood-salting and brine, which may be hot earlier or remain hot differently. |
| `claim_yd_91_5_roast_salting_and_great_loss_dispute` | dispute | Roast-level or insufficient salting is not clearly hot according to the Mechaber, while Rema records a no-expertise stringency with limited great-loss or mitzvah-feast leniency. |
| `claim_yd_91_5_travel_salt_kelipah_cracks_spices` | boundary | Travel-level salting can require kelipah; if there are cracks or spices, the whole item may be forbidden. |
| `claim_yd_91_5_sixty_and_fatty_salting_caveat` | scope_caveat | Cross-siman salting law introduces kelipah, netilat-makom, and sixty-based caveats, especially for fatty material or where the practice is to treat salting like cooking. |
| `claim_yd_91_5_no_trud_or_keboloh_except_blood` | caveat | The leniencies of being busy emitting or expelling as absorbed apply to blood contexts, not to ordinary meat-cheese or other forbidden taste transfer. |
| `claim_yd_91_5_liquid_vs_dry_absorption_caveat` | boundary | Liquid forbidden matter beside a slightly moist salted permitted item is stricter, while a fully dry item or non-salt moisture can remain a rinsing case; soft cheese is not necessarily treated as liquid. |
| `claim_yd_91_5_dry_after_salt_force_exhausted_boundary` | boundary | If the salt force has dried out and later moisture is not from the salting process, the contact is treated like an unsalted/cold case requiring rinsing. |
| `claim_yd_91_5_brine_vessel_local_spot_caveat` | remediation_boundary | Salt brine absorbed into a vessel may require hagalah, but a localized spot in wood or similar can be scraped because salted brine absorbs only to kelipah depth. |
| `claim_yd_91_5_uncertain_brine_spot_caveat` | caveat | If a hot brine or melted-fat spot on a vessel is unknown and is a minority of the vessel, some later authorities discuss nullification or hagalah when feasible. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_5.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_5_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_5/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_5/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/conflict/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Pot-salted, one-sided-salted, and travel-salted hot status with upstream grounding. | `transcripts/positive.run.txt` |
| negative | Insufficient salt and non-salt moisture remain cold/rinsing boundaries. | `transcripts/negative.run.txt` |
| boundary | Salted contact, liquid/dry absorption, and soft-cheese boundaries. | `transcripts/boundary.run.txt` |
| conflict | Great-loss/no-expertise, fatty/sixty, brine-vessel, and localized-spot caveats. | `transcripts/conflict.run.txt` |
| provenance | Selected source-chain claims and support facts are queryable from the source module. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_5/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_5/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_5/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_5/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_5"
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
