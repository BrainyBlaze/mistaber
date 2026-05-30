# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_4`
- Branch: `encode/smicha86/u08/yd-76/seif-4-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_4/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/251
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:4` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/seif-text.json` | Hebrew primary text, Ashlei Ravrevei | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:4` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/seif-translations.json` | English translations used only as comprehension aids | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:4` | `xlog/evidence/smicha86/u08/yd_76/seif_4/sources/seif-links.json` | Link metadata fetched through Sefaria MCP | review context |
## Encoded Claims
| Claim id | Source span | Encoding role | Domain escalation |
| --- | --- | --- | --- |
| `claim_yd_76_4_knife_cutting_unsalted_underroasted_roast_forbidden` | `יש מי שאוסר לחתוך בסכין צלי שאצל האש שלא נמלח כל זמן שאינו נצלה כל צרכו מפני דם שנבלע בסכין` | knife cutting of unsalted under-roasted meat is forbidden by a strict view | no |
| `claim_yd_76_4_unsalted_roast_skewer_forbidden` | `ויש מי שאוסר השפוד שצלו בו בשר בלא מליחה` | skewer used for unsalted roasted meat is forbidden by a strict view | no |
| `claim_yd_76_4_post_fire_skewer_delay_after_exuding_forbidden` | `ויש מי שהורה שאסור להשהות הצלי על השפוד לאחר שהוסר מן האש לאחר שפסק הבשר מלזוב שמא יחזור הבשר החם ויבלע ממנו` | leaving hot roast on the skewer after exuding stops is forbidden by a strict view | no |
| `claim_yd_76_4_custom_permits_all_knife_skewer_cases` | `ויש מתירין בכל זה וכן המנהג להתיר` | permissive custom permits the knife, skewer, and reabsorption-concern cases | no |
| `claim_yd_76_4_rema_zechirut_lechatchila_bedieved_permitted` | `ואנו נזהרין לכתחילה ומתירין בדיעבד` | Rema distinguishes initial caution from post-facto permission | no |
## Ontology Grounding
- Auto-reused canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict`.
- New public predicates: none.
- Review-required predicates: none.
- Grounding ledger: `xlog/evidence/smicha86/u08/yd_76/seif_4/grounding-ledger.yaml`
## XLOG Artifacts
- Program: `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_4.xlog`
- Scenarios:
  - `xlog/scenarios/smicha86/u08/yd_76/seif_4/positive.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_4/negative.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_4/boundary.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_4/conflict.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_4/provenance.xlog`
## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 6 | pass |
| negative | 0 | pass |
| boundary | 3 | pass |
| conflict | 4 | pass |
| provenance | 6 | pass |
Full validation report: `xlog/evidence/smicha86/u08/yd_76/seif_4/validation-report.md`
Explain JSON: `xlog/evidence/smicha86/u08/yd_76/seif_4/explain/*.json`
## Human Validation Checklist
- [ ] The strict knife-cutting view is correctly scoped to unsalted, not-fully-roasted meat near the fire.
- [ ] The strict skewer view is correctly scoped to a skewer used for roasting unsalted meat.
- [ ] The post-fire skewer concern is correctly scoped to removal from the fire after blood exuding has stopped.
- [ ] The permissive custom is correctly represented as permitting all three equipment/reabsorption cases.
- [ ] Rema's `lechatchila` caution and `bedieved` permission are distinguished faithfully.
- [ ] No missing source claim changes the encoded conclusion.
## Verdict Schema
- Human verdict: pending
- Required changes: pending reviewer input
- Merge allowed after approval and final validation: no
