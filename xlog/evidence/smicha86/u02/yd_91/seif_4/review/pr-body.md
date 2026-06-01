# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_4`
- Branch: `encode/smicha86/u02/yd-91/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:4` after linked source-chain expansion.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 65
- Skipped linked sources: 19
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_4/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_4/source-fetch-log.yaml`

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_4_hot_or_hot_lower_mixture_all_forbidden` | rule | Hot meat and milk mixed together, and even cold meat into hot milk or cold milk into hot meat, are entirely forbidden because the lower item prevails. |
| `claim_yd_91_4_hot_upper_on_cold_lower_requires_peeling` | boundary | When hot milk falls on cold meat, or hot meat falls into cold milk, the meat is peeled, the remaining meat is permitted, and the milk is entirely permitted. |
| `claim_yd_91_4_rema_cooked_without_required_peeling_permitted_bedieved` | exception | Rema states that where the meat required peeling, if it was not peeled and was cooked that way, it is permitted after the fact. |
| `claim_yd_91_4_both_cold_requires_rinsing_then_permitted` | boundary | If meat and milk fell into one another while both were cold, the meat is rinsed and they are permitted. |
| `claim_yd_91_4_tataah_gavar_origin` | upstream_source | The hot-cold rule is grounded in the sugya where Shmuel holds that the lower item prevails. |
| `claim_yd_91_4_talmud_hot_cold_kelipah_rinse_ladder` | upstream_source | The Talmudic ladder treats hot into hot and cold into hot as forbidden, hot into cold as requiring peeling, and cold into cold as requiring rinsing. |
| `claim_yd_91_4_rambam_hot_cold_codification` | upstream_halakhah | Rambam codifies the same hot-hot, cold-into-hot, hot-into-cold, and cold-cold distinctions for meat and milk. |
| `claim_yd_91_4_kli_rishon_heat_threshold` | boundary | The heat-transfer rule is bounded by kli rishon heat; a kli sheni does not create the same full prohibition. |
| `claim_yd_91_4_dry_or_absorbed_scope_caveat` | scope_caveat | The strongest all-forbidden result is most straightforward where liquid or sauce transfers taste; dry solid or absorbed-prohibition cases can have narrower kelipah or netilat-makom treatment. |
| `claim_yd_91_4_hot_upper_kelipah_absorption` | boundary | When the lower item is cold it cools the hot upper, but a small absorption occurs before cooling, so kelipah is required. |
| `claim_yd_91_4_irui_hot_upper_kelipah_boundary` | boundary | Hot pouring onto a cold lower item remains a kelipah case, including iruy where the stream was interrupted or not interrupted according to the cited discussion. |
| `claim_yd_91_4_kelipah_bedieved_sixty_dispute` | dispute | Rema's after-the-fact leniency is disputed: some require sixty against the forbidden peel, while others distinguish an unrecognizable or blended peel from a recognizable peel. |
| `claim_yd_91_4_both_cold_rinse_not_kelipah` | boundary | Cold meat and cheese contact requires rinsing but not kelipah. |
| `claim_yd_91_4_unrinsed_cold_cooked_sixty_caveat` | caveat | A stricter caveat records that if a cold-contact item was not rinsed and was later cooked, sixty may be required. |
| `claim_yd_91_4_kelipah_measure_definition` | measurement | The kelipah measure is a substantial peel that can be removed as one layer. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_4_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_4/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_4/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/conflict/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Both-hot and cold-into-hot cases include Talmud/Rambam/kli-rishon/liquid scope grounding. | `transcripts/positive.run.txt` |
| negative | Both-cold contact remains rinse-and-permit, with Chullin/Rambam no-kelipah grounding. | `transcripts/negative.run.txt` |
| boundary | Hot-upper kelipah, iruy, kli-sheni, dry-solid, and kelipah-measure boundaries are queryable. | `transcripts/boundary.run.txt` |
| conflict | Rema bedieved leniency is exposed alongside sixty/recognizable-kelipah and unrinsed-cold caveats. | `transcripts/conflict.run.txt` |
| provenance | Selected source-chain claims and support facts are queryable from the source module. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_4/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_4/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_4/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_4"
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
