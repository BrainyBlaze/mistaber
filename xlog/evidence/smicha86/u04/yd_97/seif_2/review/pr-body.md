# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_2`
- Branch: `encode/smicha86/u04/yd-97/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_97_2_*` ids |
| `Shulchan Arukh, Yoreh De'ah 97:2` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | primary claims |
| `Shulchan Arukh, Yoreh De'ah 97:2` | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |
| Major commentaries and linked sugyot | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/linked/*.json` | Zevachim, Taz, Ba'er Hetev, Kaf HaChayim, Rambam, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Nekudot HaKesef | `claim_yd_97_2_source_chain_*` |
| Upstream source chain | `xlog/evidence/smicha86/u04/yd_97/seif_2/sources/upstream/*.json` | Torah, Mishnah Chullin, Rambam, Tur, Beit Yosef, Bava Metzia, Pesachim, Shulchan Arukh 97:1 | upstream baseline and oven-rule confirmation |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_97/seif_2/linked-source-selection.yaml` and `second-pass-outcomes.yaml` | Selected major relevant sources only; second-pass outcomes recorded for every first-pass claim and rule | source-chain expansion gates |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_97_2_tail_fat_smeared_oven_bread_requires_internal_white_hot` | `YD 97:2` | Bread may not be baked in a tail-fat-smeared oven before internal white-hot heating. | tail_fat_smeared_oven_bread_prohibition_before_kashering | no |
| `claim_yd_97_2_internal_white_hot_permits_bread_after_kashering` | `YD 97:2` | Internal white-hot heating permits bread baking after a tail-fat smear. | internal_white_hot_kashering_permit | no |
| `claim_yd_97_2_bukhya_external_heating_not_sufficient` | `YD 97:2` | External heating is insufficient for a bukhya or similar earthenware baking surface smeared with tail fat. | external_heating_insufficient_for_bukhya | no |
| `claim_yd_97_2_source_chain_visible_fat_requires_internal_heating` | Taz/Ba'er Hetev/Kaf HaChayim/Beit Yosef | Wiping is insufficient because visible fat remains until internal heating burns it out. | source_chain_visible_fat_internal_heating_requirement | no |
| `claim_yd_97_2_source_chain_sugya_rambam_tur_baseline` | Zevachim/Bava Metzia/Pesachim/Rambam/Tur/Beit Yosef | The sugya and codifier chain confirms the smeared-oven prohibition until heating. | source_chain_sugya_rambam_tur_oven_baseline | no |
| `claim_yd_97_2_source_chain_bukhya_requires_inside_coals` | Tur/Taz/Kaf HaChayim/Peri Megadim | Bukhya needs inside coals or internal heating; external heat alone is not enough. | source_chain_bukhya_inside_coals_requirement | no |
| `claim_yd_97_2_source_chain_stuck_fat_sixty_not_sufficient` | Pitchei Teshuva citing Maharit/Chavot Daat | Sixty does not help where the oven fat is stuck in place. | source_chain_stuck_fat_sixty_strict_view | no |
| `claim_yd_97_2_source_chain_beit_ephraim_sixty_netila_leniency` | Pitchei Teshuva citing Beit Ephraim | Beit Ephraim allows sixty in every case, with netilah at the affected place. | source_chain_beit_ephraim_sixty_netila_view | no |
| `claim_yd_97_2_source_chain_partial_heating_bedieved_boundary` | Peri Megadim, Mishbezot Zahav 97:4:1 | Partial heating that burns visible fat creates a bedieved/salt boundary but not a lchatchila replacement for white-hot heating. | source_chain_partial_heating_bedieved_boundary | no |
| `claim_yd_97_2_source_chain_upstream_meat_milk_baseline` | Torah/Mishnah/Rambam/Tur/Beit Yosef | The smeared-oven rule protects the broader meat-milk prohibition baseline. | source_chain_upstream_baseline | no |

## Second-Pass Re-encoding
Every first-pass claim and rule was reviewed after source-chain expansion:
- `preserved`: internal white-hot heating remains the full ordinary permit boundary.
- `refined`: the general smeared-oven prohibition now records visible-fat/internal-heating reasoning, sixty/netilah dispute, and partial-heating bedieved boundary.
- `refined`: the bukhya rule now records the inside-coals/internal-heating requirement from Tur/Taz/Kaf HaChayim/Peri Megadim.
- rejected: none.
- escalated: none.

No public predicates were added; the encoding reused `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `normative_outcome`, and `conflict`.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_2.xlog`
- `xlog/scenarios/smicha86/u04/yd_97/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_97/seif_2/**`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Tail-fat-smeared oven bread is forbidden before internal white-hot heating; external-heated bukhya remains forbidden, including source-chain confirmations. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Clean-oven bread is outside this seif's restriction. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Internal white-hot heating permits; external heat alone, sixty/netilah dispute, and partial heating are explicit boundary cases. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | The source-level tensions between the general prohibition, internal remedy, bukhya external-heating insufficiency, partial-heating boundary, and sixty/netilah dispute are visible. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Primary and source-chain claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_2/explain/*.json`
- Direct scenario rows: positive 4, negative 0, boundary 8, conflict 4, provenance 20.
- Source refs: 28. Source claims: 10. Supports: 10. Selected linked sources: 16. Selected upstream sources: 11. Skipped linked sources: 0.
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_97/seif_2/second-pass-outcomes.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s97_seif_2 --evidence-dir xlog/evidence/smicha86/u04/yd_97/seif_2 --scenario-dir xlog/scenarios/smicha86/u04/yd_97/seif_2 --module-path xlog/programs --memory-mb 16`
- Regression evidence: 65 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_97/seif_2/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s97_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
