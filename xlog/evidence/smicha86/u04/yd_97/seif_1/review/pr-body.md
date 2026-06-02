# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_1`
- Branch: `encode/smicha86/u04/yd-97/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_97_1_*` ids |
| `Shulchan Arukh, Yoreh De'ah 97:1` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 97:1` | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/seif-translations.json` | English translations fetched through Sefaria MCP | claim comprehension aid |
| Major commentaries and linked sugyot | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/linked/*.json` | Taz, Shakh, Ba'er Hetev, Kaf HaChayim, Beur HaGra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Peleti, Mateh Yehonatan, Nekudot HaKesef, Pesachim, Zevachim, Bava Metzia, Rambam, Tur, Semag | `claim_yd_97_1_source_chain_*` |
| Upstream source chain | `xlog/evidence/smicha86/u04/yd_97/seif_1/sources/upstream/*.json` | Torah, Mishnah Chullin, Rambam, Tur, Beit Yosef, Shulchan Arukh 97:2-3 | upstream baseline and boundary claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_97/seif_1/linked-source-selection.yaml` | Selected major relevant sources only; non-selected links have skip reasons | source-chain expansion gates |

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_97_1_milk_kneaded_bread_forbidden_even_alone` | `YD 97:1` | Ordinary bread kneaded with milk is forbidden even when eaten alone. | milk_kneaded_bread_prohibition | no |
| `claim_yd_97_1_small_one_meal_milk_bread_permitted` | `YD 97:1` | Milk-kneaded bread made in a one-meal amount is permitted. | one_meal_quantity_exception | no |
| `claim_yd_97_1_distinct_shape_milk_bread_permitted` | `YD 97:1` | Milk-kneaded bread with a distinct recognizable shape is permitted. | distinct_shape_exception | no |
| `claim_yd_97_1_tail_fat_smeared_oven_bread_same_as_milk_kneaded` | `YD 97:1` | Bread baked in a tail-fat-smeared oven follows the same rule as milk-kneaded bread. | meat_fat_oven_bread_same_rule | no |
| `claim_yd_97_1_rema_shavuot_milk_and_shabbat_fat_bread_permitted` | `YD 97:1` | Rema permits Shavuot milk bread and Sabbath fat bread when treated as small and distinctly shaped. | rema_festival_and_sabbath_custom_exception | no |
| `claim_yd_97_1_rema_pastry_permitted_but_adjacent_bread_forbidden_if_fat_leaks_under` | `YD 97:1` | Rema permits meat pastries themselves but forbids adjacent bread if pastry fat leaks under it. | rema_pastry_leak_boundary | no |
| `claim_yd_97_1_source_chain_hergel_aveirah_bread_risk` | Rambam/Gemara/commentaries | The milk/fat bread ban protects against ordinary bread being eaten in the wrong meat/dairy context. | source_chain_hergel_aveirah_risk | no |
| `claim_yd_97_1_source_chain_one_meal_and_shape_boundaries` | Beit Yosef/Tur/Rambam/Kaf HaChayim/Pitchei Teshuva | One-meal and recognizable-shape exceptions are narrow anti-confusion markers. | source_chain_quantity_and_shape_boundaries | no |
| `claim_yd_97_1_source_chain_tail_fat_oven_heating_requirement` | Bava Metzia/Pesachim/Rambam/Tur/SA 97:2 | Tail-fat oven bread is forbidden unless the oven-heating requirement clears the fat. | source_chain_tail_fat_oven_heating | no |
| `claim_yd_97_1_source_chain_rema_custom_small_shape_only` | Rema/Beit Yosef/Peri Megadim | Rema's custom permission is small and shape-distinct, not general. | source_chain_rema_custom_limit | no |
| `claim_yd_97_1_source_chain_pastry_leak_and_lchatchila_boundary` | Shakh/Taz/Peri Megadim/Ba'er Hetev/Pitchei Teshuva | Pastry itself is permitted, adjacent bread is forbidden where fat leaks, and baking together remains a lchatchila concern. | source_chain_pastry_leak_boundary | no |
| `claim_yd_97_1_source_chain_remote_leak_dispute` | Shakh/Taz vs Kereti/Peleti/Mateh Yehonatan | There is a dispute whether remote visible fat spread forbids beyond the under-bread case. | source_chain_remote_leak_dispute | no |
| `claim_yd_97_1_source_chain_visible_marker_and_sweet_pastry_no_confusion` | Kaf HaChayim/Pitchei Teshuva | Visible surface fat or recognized sweet/butter forms can remove ordinary-bread confusion. | source_chain_visible_marker_boundary | no |
| `claim_yd_97_1_source_chain_upstream_meat_milk_baseline` | Torah/Mishnah/Rambam/Semag | The milk/fat bread gezeirah protects the broader meat-milk baseline. | source_chain_upstream_baseline | no |

## Second-Pass Re-encoding
Every first-pass claim and rule was reviewed after source-chain expansion:
- `preserved/refined`: milk-bread prohibition, one-meal exception, distinct-shape exception, tail-fat oven rule, and Rema custom permission.
- `split`: Rema pastry claim split into pastry-itself permission, adjacent-leak prohibition, pan lchatchila stringency, and remote-leak dispute.
- rejected: none.
- escalated: none.

No public predicates were added; the encoding reused `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `normative_outcome`, and `conflict`.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_1.xlog`
- `xlog/scenarios/smicha86/u04/yd_97/seif_1/*.xlog`
- `xlog/evidence/smicha86/u04/yd_97/seif_1/**`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_97/smicha86_u04_s97_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ordinary milk bread and tail-fat-oven bread are forbidden, with source-chain risk and oven-heating confirmation. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Plain parve bread is outside this seif's restrictions. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | One-meal amount, distinct shape, and visible marker are permission boundaries. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Rema's custom/pastry permissions are visible beside adjacent leak, pan lchatchila, and remote-leak dispute. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Primary and source-chain claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_1/explain/*.json`
- Direct scenario rows: positive 4, negative 0, boundary 5, conflict 15, provenance 28.
- Source refs: 63. Source claims: 14. Supports: 14. Selected linked sources: 52. Selected upstream sources: 10. Skipped linked sources: 31.
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_97/seif_1/second-pass-outcomes.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s97_seif_1 --evidence-dir xlog/evidence/smicha86/u04/yd_97/seif_1 --scenario-dir xlog/scenarios/smicha86/u04/yd_97/seif_1 --module-path xlog/programs --memory-mb 16`
- Regression evidence: 64 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_97/seif_1/regression/`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_1/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s97_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
