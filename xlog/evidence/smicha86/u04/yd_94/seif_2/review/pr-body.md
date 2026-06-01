# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s94_seif_2`
- Branch: `encode/smicha86/u04/yd-94/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_94/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 94:2` after the second-pass source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Sources From Sefaria MCP
| Source set | MCP evidence file | Notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 94:2` | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | direct first-pass claims |
| `Shulchan Arukh, Yoreh De'ah 94:2` | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| Direct linked commentaries and linked halakhah | `xlog/evidence/smicha86/u04/yd_94/seif_2/sources/linked/` | 35 selected refs fetched; 1 modern responsum skipped with a reason | source-chain claims |
| Link triage and second-pass ledger | `xlog/evidence/smicha86/u04/yd_94/seif_2/linked-source-selection.yaml` | Taz, Shakh, Baer Hetev, Kaf HaChayim, Beur HaGra, Peri Megadim, Kereti, Peleti, Pitchei Teshuva, Ben Ish Hai, Arukh HaShulchan, and Terumat HaDeshen | all claims |

## Second-Pass Source Chain
- Selected linked refs: `35`; upstream refs: `1`; skipped refs: `1`.
- Added five source-chain claims for double-sixty chanan rationale, known-between insertion boundary, single-sixty custom rationale, more-than-two insertion boundary, and removed-food/second-pot edge cases.
- Source facts live in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2_sources.xlog`; the main law module contains law rules and source-chain outcomes only.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_94_2_twice_inserted_without_interim_knowledge_requires_double_sixty` | `YD 94:2` | Spoon inserted twice without interim knowledge requires two times sixty. | double_sixty_measure_rule | no |
| `claim_yd_94_2_single_sixty_sufficient_view` | `YD 94:2` | Some say one measure of sixty is sufficient. | single_sixty_lenient_view | no |
| `claim_yd_94_2_custom_follows_single_sixty` | `YD 94:2` | Rema records that the custom follows the single-sixty measure. | accepted_custom_single_sixty | no |
| `claim_yd_94_2_source_chain_double_sixty_chanan_boundary` | `Terumat HaDeshen, Part I 183` | Terumat HaDeshen, Taz, Shakh, Gra, Kaf HaChayim, Peri Megadim, Kereti, Peleti, and Arukh HaShulchan explain double-sixty as a chanan/residual-absorption concern after removal and reinsertion. | source_chain_double_sixty_chanan_boundary | no |
| `claim_yd_94_2_source_chain_interim_knowledge_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 94:5:1` | Shakh, Gra, Kaf HaChayim, and related sources distinguish a known-between case from the no-interim double-sixty case. | source_chain_interim_knowledge_boundary | no |
| `claim_yd_94_2_source_chain_single_sixty_custom_boundary` | `Siftei Kohen on Shulchan Arukh, Yoreh De'ah 94:6:1` | The Rema/Terumat HaDeshen lenient track is grounded in authorities who do not apply chanan to absorbed taste in the utensil here. | source_chain_single_sixty_custom_boundary | no |
| `claim_yd_94_2_source_chain_many_insertions_boundary` | `Ben Ish Hai, Halachot 2nd Year, Korach 5:1` | Later authorities record the boundary for more than two insertions, including views that cap stringency at two measures and views requiring a measure per insertion. | source_chain_many_insertions_boundary | no |
| `claim_yd_94_2_source_chain_removed_food_second_pot_boundary` | `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 94:25:1` | Kaf HaChayim and Pitchei Teshuva preserve edge cases involving food lifted out with the spoon and a second pot lacking sixty. | source_chain_removed_food_second_pot_boundary | no |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2_sources.xlog`
- `xlog/scenarios/smicha86/u04/yd_94/seif_2/*.xlog`
- `xlog/evidence/smicha86/u04/yd_94/seif_2/**`
- `xlog/goal-ledger.yaml`

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_94/smicha86_u04_s94_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.

## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Repeated insertion without interim knowledge emits the double-sixty row. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | One insertion emits neither repeated-insertion measure outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Source-chain boundaries emit double-sixty rationale, known-between, single-sixty custom, many-insertions, and removed-food/second-pot rows without collapsing them into the first-pass rules. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the dispute between double-sixty and the single-sixty/custom positions. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_94/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_94/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_94/seif_2/explain/*.json`
- Regression directory: 44 prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u04/yd_94/seif_2/regression/`; this slice-local validator run reports the regression gate as `not_run`.
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_94/seif_2/evidence-manifest.yaml`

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
  slice_id: "smicha86_u04_s94_seif_2"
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
