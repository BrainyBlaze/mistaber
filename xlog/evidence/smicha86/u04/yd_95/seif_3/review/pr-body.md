# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_3`
- Branch: `encode/smicha86/u04/yd-95/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the checked-in XLOG faithfully represents `Shulchan Arukh, Yoreh De'ah 95:3` after source-chain expansion. All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain From Sefaria MCP
Included direct text, Taz, Yad Ephraim, Yad Avraham, Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Rabbi Akiva Eiger, Ben Ish Hai, Arukh HaShulchan, Chullin 111b, Mishneh Torah, Tur, Beit Yosef, Torah meat-milk verses, and Mishnah Chullin. Later non-core links are recorded as skipped in `linked-source-selection.yaml`.

## Legal Claims
- Direct: clean meat dishes washed in a dairy boiler are permitted by Mechaber as nat-bar-nat when no fat is attached.
- Direct: attached fat requires sixty in the water.
- Direct/Rema: one not-ben-yomo vessel permits the vessels while water is treated stringently lchatchila.
- Direct/Rema: both ben-yomo vessels washed together in a kli rishon are forbidden by custom.
- Direct/Rema: sequential washing, kli sheni washing, neutral irui, and found-dish safek cases are permitted boundaries.
- Source-chain: clean-vessel nat-bar-nat, attached-fat/mamash, mixed-plita kli-rishon custom, one-not-ben-yomo water, sequential/kli-sheni, irui, found-dish safek, and upstream nat-bar-nat/meat-milk baseline.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Mechaber clean-vessel permission row. | `transcripts/positive.run.txt` |
| negative | Rema both-ben-yomo kli-rishon prohibition row. | `transcripts/negative.run.txt` |
| boundary | Direct vessel-boundary rows plus eight source-chain rows. | `transcripts/boundary.run.txt` |
| conflict | Direct Mechaber/Rema custom dispute row is explicit. | `transcripts/conflict.run.txt` |
| provenance | Direct, linked, upstream sources and supports are queryable. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_3/explain/*.json`
- Second-pass outcomes: `xlog/evidence/smicha86/u04/yd_95/seif_3/second-pass-outcomes.yaml`
- Direct scenario rows: positive 1, negative 1, boundary 10, conflict 4, provenance 157.
- Source refs: `122`; Source claims: 16; Supports: 19.
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_3 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_3 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_3 --module-path xlog/programs --memory-mb 16`

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_3"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
