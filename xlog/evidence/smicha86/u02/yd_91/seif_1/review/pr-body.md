# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_1`
- Branch: `encode/smicha86/u02/yd-91/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:1` after commentary/upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; direct HTTP and copied source text were not used.

## Second-Pass Source Chain
- Selected linked sources: 14
- Skipped linked sources: 5 (duplicate Chullin singletons, two Peninei Halakhah modern secondary links, and off-seif Ba'er Hetev 91:4)
- Selection ledger: `xlog/evidence/smicha86/u02/yd_91/seif_1/linked-source-selection.yaml`
- Fetch ledger: `xlog/evidence/smicha86/u02/yd_91/seif_1/source-fetch-log.yaml`
- Second-pass outcomes: `xlog/evidence/smicha86/u02/yd_91/seif_1/second-pass-outcomes.yaml`

The expanded chain includes Tur, Chullin, Rambam/Mishneh Torah, Semag, Shakh, Ba'er Hetev, Kaf HaChayim, Be'er HaGolah, Pitchei Teshuva, Pri Megadim, Kereti, and Rabbi Akiva Eiger.

## What Changed In The Second Pass
- Refined actual cold meat-cheese contact to require washing, not kelipah, and to permit after rinsing.
- Refined same-towel wrapping so no actual contact is load-bearing.
- Added dry-contact boundaries: ordinary both-dry contact needs no washing, but salted or sharp dry contact still needs washing.
- Added scrubbing/scraping boundaries for grease, knife pressure, soft foods, and adhesive residue.
- Added Tur-derived lchatchila raw-food and bread-contact boundaries without inventing public predicates.
- Kept linked source-chain provenance in `smicha86_u02_s91_seif_1_sources.xlog` so normative runtime scenarios stay bounded.

## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_91_1_meat_cheese_contact_requires_washing` | `YD 91:1` | Cold meat-cheese contact requires washing and permits after rinsing. | rule | no |
| `claim_yd_91_1_same_towel_wrapping_permitted_no_contact_concern` | `YD 91:1` | Same-towel wrapping is permitted where meat and cheese do not touch. | boundary | no |
| `claim_yd_91_1_no_kelipah_for_cold_contact` | linked Chullin/Rambam | Cold contact requires washing but no kelipah. | rationale | no |
| `claim_yd_91_1_both_dry_no_washing` | linked Shakh/Ba'er Hetev/Kereti/Kaf HaChayim | Ordinary both-dry contact needs no washing. | boundary | no |
| `claim_yd_91_1_salted_or_sharp_dry_requires_washing` | linked Kaf HaChayim/Pitchei Teshuva/Pri Megadim/R. Akiva Eiger | Salted or sharp dry contact still requires washing. | boundary | no |
| `claim_yd_91_1_grease_pressure_requires_scrubbing` | linked Kaf HaChayim/Pitchei Teshuva | Grease, knife pressure, or soft/adhesive residue may require scrubbing or scraping. | boundary | no |
| `claim_yd_91_1_normally_washed_raw_food_lchatchila` | linked Tur | Raw food normally washed before use may be treated differently for lchatchila contact. | lchatchila_boundary | no |
| `claim_yd_91_1_bread_contact_boundary` | linked Tur | Bread touched by meat/cheese should not be eaten with the opposite food. | boundary | no |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_1/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_1/evidence-manifest.yaml`

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts: `approved`, `changes_requested`, `rejected`, `domain_escalation_required`
