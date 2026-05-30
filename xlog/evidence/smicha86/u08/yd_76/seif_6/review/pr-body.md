# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_6`
- Branch: `encode/smicha86/u08/yd-76/seif-6-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_6/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/253
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:6` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/seif-text.json` | Hebrew primary text, Ashlei Ravrevei | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:6` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/seif-translations.json` | English translations used only as comprehension aids | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:6` | `xlog/evidence/smicha86/u08/yd_76/seif_6/sources/seif-links.json` | Link metadata fetched through Sefaria MCP | review context |
## Encoded Claims
| Claim id | Source span | Encoding role | Domain escalation |
| --- | --- | --- | --- |
| `claim_yd_76_6_no_collection_vessel_before_edible_roasted` | `בשר שצולין בלא מליחה אין נותנין כלי תחתיו לקבל שמנונית הנוטף ממנו` | no vessel is placed under unsalted roasting meat to collect dripping fat before the threshold | no |
| `claim_yd_76_6_edible_roasted_threshold_allows_collection` | `עד שיצלה עד שיהא ראוי לאכילה על ידי צליה זו` | the edible-by-roasting threshold permits collection afterward | no |
## Ontology Grounding
- Auto-reused canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict`.
- New public predicates: none.
- Review-required predicates: none.
- Grounding ledger: `xlog/evidence/smicha86/u08/yd_76/seif_6/grounding-ledger.yaml`
## XLOG Artifacts
- Program: `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_6.xlog`
- Scenarios:
  - `xlog/scenarios/smicha86/u08/yd_76/seif_6/positive.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_6/negative.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_6/boundary.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_6/conflict.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_6/provenance.xlog`
## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 2 | pass |
| negative | 0 | pass |
| boundary | 2 | pass |
| conflict | 2 | pass |
| provenance | 2 | pass |
Full validation report: `xlog/evidence/smicha86/u08/yd_76/seif_6/validation-report.md`
Explain JSON: `xlog/evidence/smicha86/u08/yd_76/seif_6/explain/*.json`
## Human Validation Checklist
- [ ] The collection-vessel prohibition is correctly scoped to unsalted meat roasting before it is edible through roasting.
- [ ] The dripping-fat collection object is represented faithfully.
- [ ] The edible-by-roasting threshold is represented as the permission boundary.
- [ ] No missing source claim changes the encoded conclusion.
## Verdict Schema
- Human verdict: pending
- Required changes: pending reviewer input
- Merge allowed after approval and final validation: no
