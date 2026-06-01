# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u02_s91_seif_3`
- Branch: `encode/smicha86/u02/yd-91/seif-3`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u02/yd_91/seif_3/evidence-manifest.yaml`

## Human Reviewer Request
Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 91:3` after linked source-chain expansion.
All source material was fetched through Sefaria MCP; direct HTTP retrieval and manual transcription were not used.

## Second-Pass Source Chain
- Selected linked sources: 11
- Skipped linked sources: 3
- Selection artifact: `xlog/evidence/smicha86/u02/yd_91/seif_3/linked-source-selection.yaml`
- Fetch log: `xlog/evidence/smicha86/u02/yd_91/seif_3/source-fetch-log.yaml`

## Legal Claim Table
| Claim id | Role | Claim summary |
| --- | --- | --- |
| `claim_yd_91_3_meat_touched_bread_forbidden_with_cheese` | rule | Care must be taken that meat not touch bread; if meat touches the bread, the bread is forbidden to eat with cheese. |
| `claim_yd_91_3_cheese_touched_bread_forbidden_with_meat` | rule | Care must be taken that cheese not touch bread; if cheese touches the bread, the bread is forbidden to eat with meat. |
| `claim_yd_91_3_talmud_washing_no_kelipah_origin` | upstream_source | The upstream Talmudic cold-contact source requires washing but not kelipah. |
| `claim_yd_91_3_wet_contact_condition` | boundary | The bread-contact restriction applies specifically when at least one side is moist; ordinary dry contact is not the same concern. |
| `claim_yd_91_3_bread_contact_requires_washing_or_scraping` | remediation_boundary | Bread that absorbed meat or cheese contact may need washing, scraping, or peeling depending on whether the contact was on a hard outer surface or soft interior. |
| `claim_yd_91_3_soft_or_roast_absorption_stricter` | exception | Soft bread contact or roast gravy absorbed into bread is stricter; ordinary washing may not suffice before eating it with the opposite food. |
| `claim_yd_91_3_raw_meat_blood_contact_requires_scraping` | blood_boundary | Raw meat or blood contact with bread requires scraping or peeling of the contact place before eating with cheese. |

## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_3.xlog`
- `xlog/programs/corpus/yoreh_deah/siman_91/smicha86_u02_s91_seif_3_sources.xlog`
- `xlog/scenarios/smicha86/u02/yd_91/seif_3/*.xlog`
- `xlog/evidence/smicha86/u02/yd_91/seif_3/**`
- `xlog/goal-ledger.yaml`

Source facts are isolated in the `_sources.xlog` module; the normative module keeps only authority/world/condition/exception/normative rules.

## Validation Scenarios
| Scenario | Purpose | Run evidence |
| --- | --- | --- |
| positive | Moist meat-bread contact produces avoidance and cheese-pairing prohibition. | `transcripts/positive.run.txt` |
| negative | Both-dry bread contact receives the dry boundary. | `transcripts/negative.run.txt` |
| boundary | Hard-surface cheese-bread contact supports washing/scraping remediation. | `transcripts/boundary.run.txt` |
| conflict | Soft/roast absorption, raw-meat blood contact, and Talmudic washing source are queryable. | `transcripts/conflict.run.txt` |
| provenance | Selected source-chain claims and support facts are queryable from the source module. | `transcripts/provenance.run.txt` |

## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u02/yd_91/seif_3/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u02/yd_91/seif_3/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u02/yd_91/seif_3/explain/*.json`
- Final artifact manifest: `xlog/evidence/smicha86/u02/yd_91/seif_3/evidence-manifest.yaml`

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
  slice_id: "smicha86_u02_s91_seif_3"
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
