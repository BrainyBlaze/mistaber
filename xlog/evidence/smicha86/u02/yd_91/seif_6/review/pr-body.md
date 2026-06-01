# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_6`
- Branch: `encode/smicha86/u02/yd-91/seif-6`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_6/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:6` after linked source-chain expansion.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 12
- Extra upstream sources selected from commentary citations: 4
- Skipped linked sources: 2
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_6/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_6/source-fetch-log.yaml`

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_6_nonfat_contact_peeling_suffices` | boundary | The rule that salted contact forbids only to the extent of peeling applies where neither contacted piece is fatty. |
| `claim_yd_91_6_fatty_piece_forbids_both_entirely` | rule | If either the meat or cheese is fatty, the fatty piece is entirely forbidden and the neighboring piece is entirely forbidden because fat spreads. |
| `claim_yd_91_6_fat_spread_commentary` | commentary_grounding | Major commentaries explain that if either contacted item is fatty, the fat enriches the other item and the case is treated as if all of it is fatty. |
| `claim_yd_91_6_salted_like_roasted_origin` | upstream_source | Because salted food is treated like roasted-hot rather than cooked-hot, the fatty-contact rules are compared to roasting rules. |
| `claim_yd_91_6_talmud_fat_diffusion_origin` | upstream_source | The upstream sugyot distinguish lean cases from fatty cases because fat diffuses and can make the neighboring food forbidden. |
| `claim_yd_91_6_lower_upper_salting_boundary` | boundary | The stricter fatty salting transfer applies most directly when the salted forbidden item is below and the bland permitted item is above; when the salted item is above, the boundary can remain kelipah-only. |
| `claim_yd_91_6_current_practice_sixty_caveat` | scope_caveat | Current practice does not distinguish lean from fatty salting with confidence, so salting cases are measured with sixty like cooking. |
| `claim_yd_91_6_rabbinic_no_fat_leniency` | caveat | Where the prohibition is rabbinic and no fatty substance is relevant, Pri Megadim records room to be lenient rather than applying the ordinary fatty-sixty stringency. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_6.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_6_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_6/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_6/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/conflict/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | fatty-piece contact and commentary fat-spread grounding | `transcripts/positive.run.txt` |
| negative | nonfat contact remains kelipah-only | `transcripts/negative.run.txt` |
| boundary | current-practice sixty, lower/upper, Talmudic, and rabbinic/no-fat caveats | `transcripts/boundary.run.txt` |
| conflict | fatty/current-practice caveats limit the kelipah-only baseline | `transcripts/conflict.run.txt` |
| provenance | selected source-chain claims and support facts are isolated in the source module | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_6/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_6/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_6/evidence-manifest.yaml`

## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source chain.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict
Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u02_s91_seif_6"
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
