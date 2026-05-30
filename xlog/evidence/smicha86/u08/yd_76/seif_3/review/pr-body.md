# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s76_seif_3`
- Branch: `encode/smicha86/u08/yd-76/seif-3-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_76/seif_3/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/250
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 76:3`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 76` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 76 |
| `Shulchan Arukh, Yoreh De'ah 76:3` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/seif-text.json` | Hebrew primary text, Ashlei Ravrevei | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:3` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/seif-translations.json` | English translations used only as comprehension aids | all claims |
| `Shulchan Arukh, Yoreh De'ah 76:3` | `xlog/evidence/smicha86/u08/yd_76/seif_3/sources/seif-links.json` | Link metadata fetched through Sefaria MCP | review context |
## Encoded Claims
| Claim id | Source span | Encoding role | Domain escalation |
| --- | --- | --- | --- |
| `claim_yd_76_3_unpunctured_poultry_veins_forbid_until_limb_roast` | `לא נקב הורידים [בעוף] בשעת שחיטה אסור לאכלו ואפילו צלי עד שיחתוך אבר אבר ויצלה` | unpunctured poultry veins require limb-by-limb roasting | no |
| `claim_yd_76_3_limb_by_limb_roasting_permits` | `עד שיחתוך אבר אבר ויצלה` | limb-by-limb roasted permission path | no |
| `claim_yd_76_3_raw_meat_requires_cut_and_salt` | `רצה לאכול ממנו בשר חי אסור עד שיחתוך וימלח` | raw meat cut-and-salt requirement and permission boundary | no |
| `claim_yd_76_3_blood_vessels_removed_raw_permitted_without_salt` | `ואם נקר הבשר מחוטי דם אוכל אפילו בלא מליחה חי` | blood-vessel removal permits raw eating without salting | no |
| `claim_yd_76_3_blood_vessels_removed_roast_permitted_without_salt` | `ואם נקר הבשר מחוטי דם אוכל אפילו בלא מליחה ... או צלי` | blood-vessel removal permits roasting without salting | no |
| `claim_yd_76_3_blood_vessels_removed_whole_piece_permitted` | `ואפי' כולו כאחד` | blood-vessel removal permits the whole piece | no |
| `claim_yd_76_3_stringent_whole_roast_requires_veins_and_simanim_cut` | `ויש שהחמירו שלא לאכלו כולו כאחד אפילו בצלי אלא לאחר חתיכת הורידין ורוב שני הסימנים` | stringent whole-roast vein and simanim boundary | no |
## Ontology Grounding
- Auto-reused canonical predicates: `source_ref`, `source_claim`, `supports_claim`, `authority`, `world`, `holds_in`, `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict`.
- New public predicates: none.
- Review-required predicates: none.
- Grounding ledger: `xlog/evidence/smicha86/u08/yd_76/seif_3/grounding-ledger.yaml`
## XLOG Artifacts
- Program: `xlog/programs/corpus/yoreh_deah/siman_76/smicha86_u08_s76_seif_3.xlog`
- Scenarios:
  - `xlog/scenarios/smicha86/u08/yd_76/seif_3/positive.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_3/negative.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_3/boundary.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_3/conflict.xlog`
  - `xlog/scenarios/smicha86/u08/yd_76/seif_3/provenance.xlog`
## Machine Validation
| Scenario | Output rows | Status |
| --- | ---: | --- |
| positive | 7 | pass |
| negative | 0 | pass |
| boundary | 4 | pass |
| conflict | 3 | pass |
| provenance | 8 | pass |
Full validation report: `xlog/evidence/smicha86/u08/yd_76/seif_3/validation-report.md`
Explain JSON: `xlog/evidence/smicha86/u08/yd_76/seif_3/explain/*.json`
## Human Validation Checklist
- [ ] The unpunctured-poultry-vein rule is correctly scoped to slaughter-time veins in poultry.
- [ ] The limb-by-limb roasting preparation path is represented faithfully.
- [ ] The raw-meat cut-and-salt requirement and permission boundary match the source.
- [ ] Blood-vessel or blood-thread removal is correctly represented as permitting raw, roasted, and whole-piece eating without salting.
- [ ] The stringent whole-roast position is distinguished from the Mechaber whole-piece permission.
- [ ] No missing source claim changes the encoded conclusion.
## Verdict Schema
- Human verdict: pending
- Required changes: pending reviewer input
- Merge allowed after approval and final validation: no
