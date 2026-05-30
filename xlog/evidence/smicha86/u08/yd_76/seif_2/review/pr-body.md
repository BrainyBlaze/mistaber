# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_2`
- Branch: `encode/smicha86/u08/yd-76/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_2/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/249
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:2` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/seif-text.json` | Hebrew primary text, Ashlei Ravrevei | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:2` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/seif-translations.json` | English translations used only as comprehension aids | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:2` | `xlog/evidence/smicha86/u08/yd_76/seif_2/sources/seif-links.json` | Link metadata fetched through Sefaria MCP | review context |
## Encoded Claims
| Claim id | Source span | Encoding role | Domain escalation |
| --- | --- | --- | --- |
| `claim_yd_76_2_mechaber_salt_roast_without_post_wash_permitted` | `רצה למלוח צלי ולאכלו בלא הדחה עושה ואין לחוש לדם שעל המלח` | Mechaber salted roast no-post-wash permission | no |
| `claim_yd_76_2_immediate_roasting_limits_salt_permission` | `ויש מי שאומר דהני מילי כשמולחו וצולהו מיד` | cited immediate-roast limitation | no |
| `claim_yd_76_2_delayed_salt_requires_wash_before_roast` | `אבל אם שהה במלחו המלח בולע ונאסר לפיכך מדיחו יפה קודם צלייה` | delayed salting wash-before-roast boundary | no |
| `claim_yd_76_2_rema_pre_wash_and_light_salt_custom` | `והמנהג להדיחו תחילה וגם למלחו קצת כאשר נתחב בשפוד וצולהו מיד` | Rema pre-wash/light-salt custom | no |
| `claim_yd_76_2_rema_no_wash_or_no_salt_bedieved_permitted` | `מיהו אם לא הדיחו ולא מלחו כלל או מלחו בלא הדחה תחילה ונצלה כך מותר` | Rema bedieved permission | no |
| `claim_yd_76_2_rema_full_salting_duration_forbidden` | `אבל אם שהה כל כך קודם שצלאו אסור` | Rema full-salting-duration prohibition | no |
| `claim_yd_76_2_rema_hollow_poultry_same_as_meat` | `ואין חלוק בכל זה בין אווזות ושאר עופות החלולים` | hollow poultry same-rule scope | no |
| `claim_yd_76_2_rema_stuffed_poultry_cooking_requires_salting` | `אבל אם הם מלואים דינם כבשול וצריכים מליחה תחילה כמו לקדרה` | stuffed poultry cooked-food boundary | no |
| `claim_yd_76_2_rema_unsalted_roast_do_not_turn_skewer_custom` | `שלא להפך השפוד תמיד כדי שיזוב הדם` | skewer-turning custom | no |
| `claim_yd_76_2_rema_half_roast_suffices_before_cooking` | `רק שיצלנו תחלה כדי שיהא ראוי לאכילה דהיינו כחצי צלייתו` | half-roast before later cooking | no |
| `claim_yd_76_2_rema_post_roast_wash_custom` | `י"א דכל צלי צריך הדחה אחר צלייתו משום דם הדבוק בו וכן נוהגין לכתחלה` | post-roast wash custom | no |
| `claim_yd_76_2_rema_no_post_roast_wash_bedieved_permitted` | `מיהו אם לא הדיחו ואפילו בשלו כך מותר ... דנורא משאב שאיב` | no-post-roast-wash bedieved permission | no |
## Ontology Grounding
- Auto-reused canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict`.
- New public predicates: none.
- Review-required predicates: none.
- Grounding ledger: `xlog/evidence/smicha86/u08/yd_76/seif_2/grounding-ledger.yaml`
## XLOG Artifacts
- Program: `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_2.xlog`
- Scenarios:
  - `xlog/scenarios/smicha86/u08/yd_76/seif_2/positive.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_2/negative.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_2/boundary.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_2/conflict.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_2/provenance.xlog`
## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 12 | pass |
| negative | 0 | pass |
| boundary | 5 | pass |
| conflict | 5 | pass |
| provenance | 12 | pass |
Full validation report: `xlog/evidence/smicha86/u08/yd_76/seif_2/validation-report.md`
Explain JSON: `xlog/evidence/smicha86/u08/yd_76/seif_2/explain/*.json`
## Human Validation Checklist
- [ ] Salted roast without post-salt washing is correctly attributed to Mechaber.
- [ ] The immediate-roasting and delayed-salting wash boundary is represented faithfully.
- [ ] Rema's lchatchila wash/light-salt custom is distinguished from bedieved permissions.
- [ ] Full salting-duration before roasting is correctly marked forbidden.
- [ ] Hollow-poultry scope and stuffed-poultry cooked-food boundary are accurate.
- [ ] Skewer-turning, half-roast before later cooking, and post-roast-washing boundaries are faithful.
- [ ] No missing source claim changes the encoded conclusion.
## Verdict Schema
- Human verdict: pending
- Required changes: pending reviewer input
- Merge allowed after approval and final validation: no
