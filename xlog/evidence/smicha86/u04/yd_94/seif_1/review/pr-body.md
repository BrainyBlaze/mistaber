# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_1`
- Branch: `encode/smicha86/u04/yd-94/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:1` after the second-pass source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:1` | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | direct first-pass claims |
| `Shulchan Arukh, Yoreh De'ah 94:1` | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| Direct linked commentaries and linked halakhah | `xlog/evidence/smicha86/u04/yd_94/seif_1/sources/linked/` | 58 selected refs fetched; 4 quoting/modern links skipped with reasons | source-chain claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_94/seif_1/linked-source-selection.yaml` | Taz, Tur, Yad Avraham, Shakh, YD 98, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Peleti, RAE, Mateh Yehonatan, Ben Ish Hai, Nekudot HaKesef, and Zevachim | all claims |

## Second-Pass Source Chain
- Selected linked refs: `58`; upstream refs: `1`; skipped refs: `4`.
- Added five source-chain claims for inserted-part extent, ben-yomo first-utensil use, metal heat-transfer dispute, first-opinion custom, and known-absorption taste/sixty measurement.
- Source facts live in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1_sources.xlog`; the main law module contains law rules and source-chain outcomes only.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_1_spoon_inserted_measure_inserted_part` | `Shulchan Arukh, Yoreh De'ah 94:1` | Opposite-kind spoon insertion is measured against the inserted spoon part. | inserted_part_measure_rule | no |
| `claim_yd_94_1_ben_yomo_requires_recent_first_utensil_use` | `Shulchan Arukh, Yoreh De'ah 94:1` | Ben-yomo means used in a first utensil within twenty-four hours. | ben_yomo_condition | no |
| `claim_yd_94_1_metal_spoon_whole_spoon_view` | `Shulchan Arukh, Yoreh De'ah 94:1` | Some say a metal spoon is measured entirely because part-heating heats the whole. | metal_spoon_stringent_view | no |
| `claim_yd_94_1_first_opinion_primary_custom` | `Shulchan Arukh, Yoreh De'ah 94:1` | Rema says the first opinion is primary and customary. | custom_prefers_inserted_part | no |
| `claim_yd_94_1_source_chain_inserted_part_extent_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 94:1:1` | Major commentaries refine what counts as the inserted part, including known extent, default spoon-head estimate, and pot/food/vapor-space boundaries. | source_chain_inserted_part_extent_boundary | no |
| `claim_yd_94_1_source_chain_ben_yomo_kli_rishon_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 94:2:1` | Taz, Shakh, later commentaries, and Nekudot HaKesef bound ben-yomo to dairy/meat use in a first utensil within twenty-four hours, with water-use and heat-threshold distinctions. | source_chain_ben_yomo_kli_rishon_boundary | no |
| `claim_yd_94_1_source_chain_metal_heat_dispute_boundary` | `Zevachim 96b:13` | Tur, Gra/Zevachim, Shakh, Peri Megadim, Kereti/Peleti, and others preserve the metal-spoon dispute while limiting whether absorbed taste travels through the whole utensil. | source_chain_metal_heat_dispute_boundary | no |
| `claim_yd_94_1_source_chain_first_opinion_custom_boundary` | `Ben Ish Hai, Halachot 2nd Year, Korach 6:1` | Shakh, Baer Hetev, Kaf HaChayim, and Ben Ish Hai record that custom follows the first opinion while later practice may be stricter for metal absent significant loss. | source_chain_first_opinion_custom_boundary | no |
| `claim_yd_94_1_source_chain_known_absorption_measure_boundary` | `Shulchan Arukh, Yoreh De'ah 98` | YD 98 and commentaries anchor the spoon case in the taste-or-sixty framework, distinguishing known absorbed amount from unknown emitted amount. | source_chain_known_absorption_measure_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_1/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Output rows | Run evidence |
| --- | --- | --- | --- | --- |
| positive | Ben-yomo spoon insertion emits inserted-part measure and ben-yomo condition rows. | XLOG constraints in scenario | 2 | `transcripts/positive.run.txt` |
| negative | Not-ben-yomo insertion emits no inserted-part or whole-spoon measure rows. | XLOG constraints in scenario | 0 | `transcripts/negative.run.txt` |
| boundary | Metal-spoon yesh-omrim view, Rema custom preference, and five source-chain boundaries are represented without a whole-spoon custom row. | XLOG constraints in scenario | 12 | `transcripts/boundary.run.txt` |
| conflict | Records the authority dispute between the whole-metal-spoon view and the custom-followed first opinion. | XLOG constraints in scenario | 2 | `transcripts/conflict.run.txt` |
| provenance | Source refs, source claims, and rule-support facts are queryable. | XLOG constraints in scenario | 80 | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_1/explain/*.json`
- Regression evidence: 43 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_1/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source and source-chain expansion.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u04_s94_seif_1"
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
