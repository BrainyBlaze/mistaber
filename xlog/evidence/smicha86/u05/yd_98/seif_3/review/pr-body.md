# Human Validation: Mistaber XLOG YD 98:3

## Scope
- Slice: `smicha86_u05_s98_seif_3`
- Source: Shulchan Arukh, Yoreh De'ah 98:3
- Branch: `encode/smicha86/u05/yd-98/seif-3`

## Source Acquisition
- Source text and translations were fetched through Sefaria MCP only.
- Direct HTTP scraping was not used.
- Manual transcription was not used.

## Encoded Claims
- `claim_yd_98_3_spill_exception_limits_prior_leniencies`: YD 98:2 spilled-mixture leniencies apply only when the mixture spilled.
- `claim_yd_98_3_present_unmeasurable_mixture_forbidden`: A forbidden/permitted mixture that is before us and cannot be measured is forbidden.
- `claim_yd_98_3_rabbinic_prohibition_still_forbidden`: The present-unmeasurable prohibition applies even when the underlying prohibition is rabbinic.

## Machine Validation
- Positive scenario: present unmeasurable mixture is forbidden.
- Negative scenario: spilled known-majority case is outside the present-before-us prohibition.
- Boundary scenario: rabbinic prohibition remains forbidden; measurable present mixture is outside this rule.
- Conflict scenario: spilled-mixture leniency boundary is distinguished from present unmeasurable prohibition.
- Provenance scenario: source claims and rule-support facts are queryable.

## Evidence
- Manifest: `xlog/evidence/smicha86/u05/yd_98/seif_3/evidence-manifest.yaml`
- Source claims: `xlog/evidence/smicha86/u05/yd_98/seif_3/source-claims.yaml`
- Grounding ledger: `xlog/evidence/smicha86/u05/yd_98/seif_3/grounding-ledger.yaml`
- QA run: `xlog/evidence/smicha86/u05/yd_98/seif_3/qa-run.yaml`
- Validation report: `xlog/evidence/smicha86/u05/yd_98/seif_3/validation-report.md`

## Human Review Request
Please verify whether the normalized claims and XLOG outcomes faithfully encode YD 98:3.
