# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_7`
- Branch: `encode/smicha86/u04/yd-95/seif-7`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_7/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG encoding faithfully represents `Shulchan Arukh, Yoreh De'ah 95:7` after commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.

## What Changed In Second Pass
- Preserved Mechaber's permission: salt from a meat bowl may be put into milk.
- Refined Rema's praiseworthy stringency as a lchatchila practice, not an after-fact prohibition.
- Added source-chain claims for Shakh/Taz/Gra, Kaf HaChayim, Peri Megadim, Pitchei Teshuva/Radbaz, Nekudot HaKesef, Chullin/Tosafot/Rosh/Tur/SA 105, Semag, Issur VeHeter, Torah, Mishnah, and Rambam.
- Re-encoded boundaries for dry clean salt, forbidden bowls, moist salt after the fact, dirty-hands separate salt vessels, and earthenware-specific stringency.
- Refreshed all checked-in XLOG scenarios and provenance constraints; no transcript/string oracle is used.

## Sources From Sefaria MCP
| Source group | MCP evidence | Used for claim ids |
| --- | --- | --- |
| Primary seif | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/seif-text.json` | first-pass direct claims |
| Direct linked commentaries | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/linked/*.json` | source-chain commentary claims |
| Upstream Talmud/Rishonim/cross-siman | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/upstream/*.json` | Tosafot/Rosh/Tur/SA 105 source-chain claims |
| Torah/Mishnah/Rambam/Semag baseline | `xlog/evidence/smicha86/u04/yd_95/seif_7/sources/upstream/*.json` | basar-bechalav upstream baseline |

Full fetch ledger: `xlog/evidence/smicha86/u04/yd_95/seif_7/source-fetch-log.yaml`.
Selection ledger: `xlog/evidence/smicha86/u04/yd_95/seif_7/linked-source-selection.yaml`.

## Legal Claim Table
| Claim id | Source basis | Second-pass outcome | Needs escalation |
| --- | --- | --- | --- |
| `claim_yd_95_7_mechaber_salt_from_meat_bowl_into_milk_permitted` | SA YD 95:7 | preserved | no |
| `claim_yd_95_7_rema_stringency_for_salt_from_meat_bowl_praiseworthy` | SA/Rema YD 95:7 plus Nekudot/Kaf/PM | refined | no |
| `claim_yd_95_7_rema_stringency_is_lchatchila` | SA/Rema YD 95:7 | preserved | no |
| `claim_yd_95_7_source_chain_no_vessel_extraction_rationale` | Shakh/Taz/Gra/Tosafot/Rosh/Tur/SA 105 | added | no |
| `claim_yd_95_7_source_chain_forbidden_bowl_extension` | Shakh/Baer/Kaf/PM/SA 105 | added | no |
| `claim_yd_95_7_source_chain_moist_salt_boundary` | Kaf HaChayim and Peri Megadim | added | no |
| `claim_yd_95_7_source_chain_separate_salt_vessels_practice` | Maharshal via Taz, Baer Hetev, Kaf, PM | added | no |
| `claim_yd_95_7_source_chain_earthenware_boundary` | Pitchei Teshuva citing Radbaz | added | no |
| `claim_yd_95_7_source_chain_tosafot_rosh_tur_105_baseline` | Chullin/Tosafot/Rosh/Tur/SA 105 | added | no |
| `claim_yd_95_7_source_chain_basar_bechalav_upstream_baseline` | Torah/Mishnah/Rambam/Semag | added | no |

Full claim ledger: `xlog/evidence/smicha86/u04/yd_95/seif_7/source-claims.yaml`.
Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_95/seif_7/second-pass-outcomes.yaml`.

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_95/smicha86_u04_s95_seif_7.xlog`
- `xlog/scenarios/smicha86/u04/yd_95/seif_7/*.xlog`
- `xlog/evidence/smicha86/u04/yd_95/seif_7/**`

The program uses existing canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `legal_category`, `condition`, `exception_to`, `conflict`, and `normative_outcome`. No new public predicate proposal was introduced.

## Validation Scenarios
| Scenario | Purpose | Run rows | Status |
| --- | --- | ---: | --- |
| positive | Mechaber permission plus dry-salt source-chain rationale | 2 | pass |
| negative | Salt not from a meat bowl produces no YD 95:7 conclusion | 0 | pass |
| boundary | Forbidden-bowl, moist-salt, dirty-hands, earthenware, and upstream boundaries | 7 | pass |
| conflict | Mechaber/Rema conflict plus source-chain refinements | 9 | pass |
| provenance | All source claims and rule-support facts are queryable | 20 | pass |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_7/validation-report.md`
- QA run: `xlog/evidence/smicha86/u04/yd_95/seif_7/qa-run.yaml`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_7/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_7/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u04/yd_95/seif_7/evidence-manifest.yaml`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_7 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_7 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_7 --module-path xlog/programs --memory-mb 16`
- Source refs: 27. Source claims: 10. Supports: 10. Selected linked sources: 13. Skipped linked sources: 0.

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Commentary/upstream expansion changes are semantically faithful.
- [ ] Every first-pass claim/rule has a preserved/refined/split/rejected/escalated outcome.
- [ ] XLOG rules encode the claims without unsupported assumptions.
- [ ] Authority, dispute, exception, and lchatchila/after-fact boundaries are faithful.
- [ ] Ontology reuse is acceptable; no canonical predicate was bypassed.
- [ ] Validation scenarios cover meaningful positive, negative, boundary, conflict, and provenance cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
