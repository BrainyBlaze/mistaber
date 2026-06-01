# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_2`
- Branch: `encode/smicha86/u04/yd-95/seif-2`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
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

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: `changes_requested`, `domain_escalation_required`.
