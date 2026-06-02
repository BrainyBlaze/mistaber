# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u04_s95_seif_4`
- Branch: `encode/smicha86/u04/yd-95/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Evidence manifest: `xlog/evidence/smicha86/u04/yd_95/seif_4/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the checked-in XLOG faithfully represents `Shulchan Arukh, Yoreh De'ah 95:4` after source-chain expansion. All source material was fetched through Sefaria MCP; direct HTTP and manual transcription were not used.

## Source Chain From Sefaria MCP
Included direct Shulchan Arukh text, Taz, Shakh, Ba'er Hetev, Kaf HaChayim, Gra, Pitchei Teshuva, Peri Megadim, Kereti/Peleti, Mateh Yehonatan, Ben Ish Hai, Arukh HaShulchan, Nekudot HaKesef, Rabbi Akiva Eiger, Avodah Zarah 67b, Mishneh Torah, Shulchan Arukh/Tur/Beit Yosef YD 103, Chullin 111b, Tur and Beit Yosef YD 95, Torah meat-milk verses, and Mishnah Chullin. Later non-core contemporary/responsa links are recorded as skipped in `linked-source-selection.yaml`.

## Legal Claims
- Direct: ashes placed into hot boiler water before the dishes permit the vessels even when fat is attached.
- Direct: the ash rationale is `noten taam lifgam`.
- Source-chain: Taz/Shakh/Gra/Ba'er Hetev/Peri Megadim record the major objection boundary; this is explicit conflict evidence, not hidden.
- Source-chain: Kaf HaChayim, Arukh HaShulchan, and Ben Ish Hai record acceptance/practice, while preserving timing, amount, and caution boundaries.
- Source-chain: actual-substance and absorbed-wall-taste boundaries prevent extending the seif into a blanket permit.
- Upstream: Avodah Zarah/Rambam/YD 103 define taam-lifgam from beginning to end; Torah/Mishnah/Chullin/Rambam/Tur/Beit Yosef keep the meat-milk context explicit.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Mechaber ash-before-dishes permission row. | `transcripts/positive.run.txt` |
| negative | Ashes added after dishes produce no permission row. | `transcripts/negative.run.txt` |
| boundary | Direct ash boundary plus seven source-chain rows. | `transcripts/boundary.run.txt` |
| conflict | Exception to YD 95:3 plus explicit Taz/Shakh objection conflict. | `transcripts/conflict.run.txt` |
| provenance | Direct, linked, upstream sources and supports are queryable. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u04/yd_95/seif_4/validation-report.md`
- Second-pass outcome ledger: `xlog/evidence/smicha86/u04/yd_95/seif_4/second-pass-outcomes.yaml`
- `xlog run` transcripts: `xlog/evidence/smicha86/u04/yd_95/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u04/yd_95/seif_4/explain/*.json`
- Validator command: `python xlog/tools/run_xlog_slice_validation.py --slice-id smicha86_u04_s95_seif_4 --evidence-dir xlog/evidence/smicha86/u04/yd_95/seif_4 --scenario-dir xlog/scenarios/smicha86/u04/yd_95/seif_4 --module-path xlog/programs --memory-mb 16`
- Scenario rows: positive 1, negative 0, boundary 8, conflict 5, provenance 55.
- Source refs: 37. Source claims: 9. Supports: 9. Selected linked sources: 21. Skipped linked sources: 5.

## Required Verdict
```yaml
human_verdict:
  slice_id: "smicha86_u04_s95_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts: approved, changes_requested, rejected, domain_escalation_required.
