# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_6`
- Branch: `encode/smicha86/u04/yd-94/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:6` together with the cited commentary and upstream source chain.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires the normal post-approval gate.
All source material was fetched through Sefaria MCP. No direct HTTP or manual transcription was used.

## Sources From Sefaria MCP
| Source group | MCP evidence | Used for |
| --- | --- | --- |
| Base text and translations | `sources/seif-text.json`, `sources/seif-translations.json` | direct YD 94:6 claims |
| Link inventory | `sources/seif-links.json` | source triage and skip ledger |
| Selected linked sources | `sources/linked/*.json`; see `linked-source-selection.yaml` | 32 selected direct commentaries/super-commentaries |
| Upstream source chain | `sources/linked/tur_yoreh_deah_94.json`, `beit_yosef_yoreh_deah_94.json`, `sefer_haterumah_*`, `avodah_zarah_76a.json`, `tosafot_on_avodah_zarah_76a.json`, `chullin_108b.json`, `mishneh_torah_forbidden_foods_9_23.json`, `deuteronomy_14_21.json` | Tur, Beit Yosef, Sefer HaTerumah, Talmud/Tosafot, Rambam, Torah |
| Skipped links | `linked-source-selection.yaml` | 4 non-selected/cross-topic links with reasons |

## Legal Claim Table
| Claim id | Source role | Claim summary | Needs escalation |
| --- | --- | --- | --- |
| `claim_yd_94_6_absorbed_meat_measured_only_against_absorbed_meat` | direct YD 94:6 | Known absorbed meat in onions or vegetables cooked in a dairy pot requires sixty only against absorbed meat. | no |
| `claim_yd_94_6_no_chanan_extension_because_all_permitted` | direct Rema | Chanan extension does not apply while everything remains permitted. | no |
| `claim_yd_94_6_water_between_cookings_not_measured` | direct Rema | Water boiled in the dairy pot within twenty-four hours is not itself the measure target. | no |
| `claim_yd_94_6_measure_only_against_milk_absorbed_by_pot` | direct Rema | The water-between-cookings case measures only against milk absorbed by the pot. | no |
| `claim_yd_94_6_source_chain_absorbed_taste_measurement_boundary` | second-pass source chain | Tur, Beit Yosef, Sefer HaTerumah, Taz, Shakh, Peri Megadim, and Kaf HaChayim confirm known absorbed-taste measurement rather than whole-vegetable measurement. | no |
| `claim_yd_94_6_source_chain_no_chanan_heter_absorption_boundary` | second-pass source chain | Tosafot, Tur, Shakh, Gra, and Peri Megadim frame no-chanan as heter/nat-bar-nat absorption, not a broad exemption. | no |
| `claim_yd_94_6_source_chain_water_nat_bar_nat_measurement_boundary` | second-pass source chain | Water cooked between dairy and meat use is an intermediate permitted-taste stage, so only absorbed milk remains relevant. | no |
| `claim_yd_94_6_source_chain_forbidden_absorption_boundary` | second-pass boundary | If the absorbed food already contains meat-and-milk or other forbidden taste, the whole food can become the measure target. | no |
| `claim_yd_94_6_source_chain_onion_food_status_boundary` | second-pass boundary | The XLOG records measurement target only; it does not unconditionally permit the onion or vegetable itself. | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_6.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_6_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_6/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_6/**`

The source facts are isolated in `_sources.xlog`. The main program contains the law and source-chain outcome rules. Scenario files encode expectations with XLOG constraints; there is no separate script oracle for legal correctness.

## Machine Validation Evidence
| Scenario | Rows | Status |
| --- | ---: | --- |
| positive | 2 | pass |
| negative | 0 | pass |
| boundary | 7 | pass |
| conflict | 0 | pass |
| provenance | 60 | pass |

- Machine status: `pass`
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_6/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_6/explain/*.json`
- Second-pass ledger: `xlog/evidence/smicha86/u04/yd_94/seif_6/second-pass-outcomes.yaml`
- Source refs: `42`; Source claims: 9; Supports: 9.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s94_seif_6 --evidence-dir xlog/evidence/smicha86/u04/yd_94/seif_6 --scenario-dir xlog/scenarios/smicha86/u04/yd_94/seif_6 --module-path xlog/programs --memory-mb 16`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited base text, commentaries, and upstream sources.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, exception, and boundary handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s94_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:
- approved
- changes_requested
- rejected
- domain_escalation_required
