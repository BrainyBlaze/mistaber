# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s97_seif_3`
- Branch: `encode/smicha86/u04/yd-97/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_97/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 97:3`.

## Sources From Sefaria MCP
| Source ref | MCP evidence file | Used for claim ids |
| --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 97:3` | `sources/seif-text.json`, `sources/seif-translations.json` | primary claims |
| Major commentaries and linked sugyot | `sources/linked/*.json` | `claim_yd_97_3_source_chain_*` |
| Upstream source chain | `sources/upstream/*.json` | YD 108 context and meat-milk baseline |
| Link triage and second-pass ledger | `linked-source-selection.yaml`, `second-pass-outcomes.yaml` | source-chain expansion gates |

## Legal Claim Table
| Claim id | Claim summary | Needs escalation |
| --- | --- | --- |
| `claim_yd_97_3_bread_baked_with_roast_forbidden_with_milk_small_oven` | Small-oven bread baked with roast is forbidden with milk. | no |
| `claim_yd_97_3_fish_roasted_with_meat_forbidden_with_milk_small_oven` | Small-oven fish roasted with meat is forbidden with milk. | no |
| `claim_yd_97_3_large_open_oven_permits_with_milk` | A large open oven permits the bread or fish with milk. | no |
| `claim_yd_97_3_covered_roast_permits_even_narrow_oven` | Covered roast blocks the concern even in a narrow oven. | no |
| `claim_yd_97_3_covered_pastida_opening_permits_even_narrow_oven` | Covered pastida opening blocks the concern even in a narrow oven. | no |
| `claim_yd_97_3_source_chain_reicha_lchatchila_small_oven_stringency` | Shakh/Arukh HaShulchan distinguish avoidable milk use from YD 108 bedieved reicha. | no |
| `claim_yd_97_3_source_chain_yd108_bedieved_reicha_not_milta` | YD 108 provides the bedieved reicha-not-milta contrast. | no |
| `claim_yd_97_3_source_chain_fish_issur_not_sakanah` | Fish-with-meat here is issur analysis, not the separate danger topic. | no |
| `claim_yd_97_3_source_chain_no_reicha_without_oven_enclosure` | Reicha applies in an oven enclosure, not open side-by-side roasting. | no |
| `claim_yd_97_3_source_chain_large_open_oven_reicha_boundary` | Twelve-esronim open oven is the permissive boundary. | no |
| `claim_yd_97_3_source_chain_large_oven_floor_measure_required` | One view requires floor capacity for the twelve-esronim measure. | no |
| `claim_yd_97_3_source_chain_large_oven_cavity_measure_leniency` | Yad Eliyahu allows whole-cavity capacity for the twelve-esronim measure. | no |
| `claim_yd_97_3_source_chain_covered_items_block_reicha` | Covered roast/pastida exceptions are preserved by the source chain. | no |
| `claim_yd_97_3_source_chain_upstream_meat_milk_baseline` | The rule protects the broader meat-milk baseline. | no |

## Second-Pass Re-encoding
Every first-pass claim and rule was reviewed after source-chain expansion:
- `refined`: small-oven bread/fish prohibitions now carry lchatchila reicha reasoning and fish-as-issur-not-danger scope.
- `refined`: large-open-oven permission now records floor-vs-cavity measurement dispute.
- `preserved`: covered roast and covered pastida opening exceptions.
- rejected: none.
- escalated: none.

No public predicates were added; the encoding reused `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `normative_outcome`, and `conflict`.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Small-oven bread/fish prohibitions and source-chain lchatchila/fish refinements. | `transcripts/positive.run.txt` |
| negative | Plain bread outside the seif. | `transcripts/negative.run.txt` |
| boundary | Large open oven, covered items, no-oven boundary, and 12-esronim dispute. | `transcripts/boundary.run.txt` |
| conflict | Primary exception conflicts plus lchatchila/bedieved and floor/cavity disputes. | `transcripts/conflict.run.txt` |
| provenance | Primary and source-chain claims and rule-support facts. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_97/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_97/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_97/seif_3/explain/*.json`
- Direct scenario rows: positive 5, negative 0, boundary 9, conflict 5, provenance 28.
- Source refs: 39. Source claims: 14. Supports: 14. Selected linked sources: 26. Selected upstream sources: 12. Skipped linked sources: 1.
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_97/seif_3/second-pass-outcomes.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s97_seif_3 --evidence-dir xlog/evidence/smicha86/u04/yd_97/seif_3 --scenario-dir xlog/scenarios/smicha86/u04/yd_97/seif_3 --module-path xlog/programs --memory-mb 16`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_97/seif_3/evidence-manifest.yaml`

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s97_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
