# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_2`
- Branch: `encode/smicha86/u04/yd-95/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_2/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the checked-in XLOG faithfully represents `Shulchan Arukh, Yoreh De'ah 95:2` after source-chain expansion. All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain From Sefaria MCP
Included direct text, Taz, Yad Avraham, Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Peleti, Rabbi Akiva Eiger, Mateh Yehonatan, Ben Ish Hai, Chullin 111b, Mishneh Torah, Tur, Beit Yosef, Shulchan Arukh YD 96, Torah meat-milk verses, and Mishnah Chullin. Later non-core modern links are recorded as skipped in `linked-source-selection.yaml`.

## Legal Claims
- Direct: egg cooked in water in a clean dairy vessel may be placed into chicken lchatchila.
- Direct: egg cooked with meat, even in its shell, may not be eaten with kutach.
- Direct/Rema: cooked or roasted nat-bar-nat is prohibited lchatchila for eating with the opposite food but permitted bedieved.
- Direct/Rema: opposite-vessel placement, only-placed-on-vessel cases, and not-ben-yomo/pagum non-sharp food remain permitted boundaries.
- Direct/Rema: sharp food cooked in a meat vessel or crushed in a meat mortar is forbidden with milk until sixty; minor spice alone does not create sharp-food status.
- Source-chain: egg-shell absorption, Talmud/Rambam nat-bar-nat basis, Rema custom, vessel/iruy boundary, not-ben-yomo permission, charif exception, minor-spice boundary, and Torah/Mishnah/Rambam meat-milk baseline.

## Second-Pass Re-encoding
Every first-pass claim and rule was reviewed after linked commentary and upstream source-chain expansion:
- `refined`: dairy-pot egg permission now carries clean-vessel and egg-shell absorption boundaries.
- `refined`: meat-pot egg prohibition remains tied to shell absorption.
- `refined`: Rema lchatchila stringency and bedieved permission are separated as distinct custom outcomes.
- `refined`: opposite-vessel placement, only-placed-on-vessel, and not-ben-yomo permissions remain distinct boundary cases.
- `refined`: sharp-food absorbed-taste stringency and minor-spice exclusion are preserved through the charif source chain.
- rejected: none.
- `escalated`: none.

No public predicates were added; the encoding reused canonical source, authority, case-category, condition, outcome, and conflict predicates. Full outcome ledger: `xlog/evidence/smicha86/u04/yd_95/seif_2/second-pass-outcomes.yaml`.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Dairy-pot egg permission row. | `transcripts/positive.run.txt` |
| negative | Meat-pot egg prohibition row, no dairy-pot permission. | `transcripts/negative.run.txt` |
| boundary | Direct sharp/minor-spice rows plus eight source-chain boundary rows. | `transcripts/boundary.run.txt` |
| conflict | Any explicit conflict row fails. | `transcripts/conflict.run.txt` |
| provenance | Direct, linked, upstream sources and supports are queryable. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_2/explain/*.json`
- Direct scenario rows: positive 1, negative 1, boundary 11, conflict 2, provenance 128.
- Source refs: `94`; Source claims: 17; Supports: 18.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_2 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_2 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_2 --module-path xlog/programs --memory-mb 16`

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
