# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_5`
- Branch: `encode/smicha86/u08/yd-76/seif-5-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_5/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/252
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:5`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:5` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/seif-text.json` | Hebrew primary text, Ashlei Ravrevei | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:5` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/seif-translations.json` | English translations used only as comprehension aids | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:5` | `xlog/evidence/smicha86/u08/yd_76/seif_5/sources/seif-links.json` | Link metadata fetched through Sefaria MCP | review context |
## Encoded Claims
| Claim id | Source span | Encoding role | Domain escalation |
| --- | --- | --- | --- |
| `claim_yd_76_5_red_loaf_from_unsalted_roast_permitted` | `צלי שלא נמלח וחתכו על גבי ככר אף על פי שיש בככר מראה אודם מותר אם נצלה עד כדי שהוא ראוי לאכילה לרוב בני אדם` | red-appearing loaf from unsalted roast is permitted after the edible-for-most threshold | no |
| `claim_yd_76_5_half_roasted_counts_fit_for_most_people` | `דהיינו חצי צלייתו` | Rema defines the edible threshold as half-roasted | no |
| `claim_yd_76_5_meat_juice_without_loaf_permitted` | `וה\"ה שהמוהל בלא ככר נמי שרי` | meat juice alone without a loaf is likewise permitted | no |
## Ontology Grounding
- Auto-reused canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict`.
- New public predicates: none.
- Review-required predicates: none.
- Grounding ledger: `xlog/evidence/smicha86/u08/yd_76/seif_5/grounding-ledger.yaml`
## XLOG Artifacts
- Program: `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_5.xlog`
- Scenarios:
  - `xlog/scenarios/smicha86/u08/yd_76/seif_5/positive.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_5/negative.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_5/boundary.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_5/conflict.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_5/provenance.xlog`
## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 4 | pass |
| negative | 0 | pass |
| boundary | 2 | pass |
| conflict | 2 | pass |
| provenance | 3 | pass |
Full validation report: `xlog/evidence/smicha86/u08/yd_76/seif_5/validation-report.md`
Explain JSON: `xlog/evidence/smicha86/u08/yd_76/seif_5/explain/*.json`
## Human Validation Checklist
- [ ] The loaf permission is correctly scoped to unsalted roast cut over bread with red appearance.
- [ ] The permission is correctly conditioned on meat that is fit to eat for most people.
- [ ] Rema's half-roasted threshold is represented faithfully.
- [ ] The meat-juice-without-loaf extension is represented faithfully.
- [ ] No missing source claim changes the encoded conclusion.
## Verdict Schema
- Human verdict: pending
- Required changes: pending reviewer input
- Merge allowed after approval and final validation: no
