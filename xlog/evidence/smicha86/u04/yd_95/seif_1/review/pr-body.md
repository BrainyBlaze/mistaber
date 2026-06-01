# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_1`
- Branch: `encode/smicha86/u04/yd-95/seif-1`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_1/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the checked-in XLOG faithfully represents `Shulchan Arukh, Yoreh De'ah 95:1` after source-chain expansion. All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain From Sefaria MCP
Included direct text, Taz, Tur, Yad Avraham, Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Be'er HaGolah, Pitchei Teshuva, Peri Megadim, Kereti, Peleti, Rabbi Akiva Eiger, Mateh Yehonatan, Ben Ish Hai, Chullin 111b, Mishneh Torah, Semag, Torah meat-milk verses, and Mishnah Chullin.

## Legal Claims
- Direct: cooked fish in clean meat pot may be eaten with kutach.
- Direct: roasted fish in clean meat pot may be eaten with kutach.
- Direct: permission is nat-bar-nat deheteira.
- Direct: unwashed pot with residue over one-sixtieth forbids eating with kutach.
- Source-chain: Talmud/Rambam basis, initial-use boundary, cooked/roasted dispute, clean-pot presumption, and deheteira-not-issura/charif boundary.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Cooked clean-pot permission row. | `transcripts/positive.run.txt` |
| negative | Unclean residue row, no clean-pot permission. | `transcripts/negative.run.txt` |
| boundary | Roasted direct row plus five source-chain boundary rows. | `transcripts/boundary.run.txt` |
| conflict | Any explicit conflict row fails. | `transcripts/conflict.run.txt` |
| provenance | Direct, linked, upstream sources and supports are queryable. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_1/explain/*.json`

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: `changes_requested`, `domain_escalation_required`.
