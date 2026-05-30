# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_6`
- Branch: `encode/smicha86/u08/yd-73/seif-6-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_6/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/247
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:6`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 73 |
| `Shulchan Arukh, Yoreh De'ah 73:6` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 73:6 claim ids |
| `Shulchan Arukh, Yoreh De'ah 73:6` | `xlog/evidence/smicha86/u08/yd_73/seif_6/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_6_roasted_poultry_liver_found_permitted` | `YD 73:6` | When liver is found in roasted poultry, it is permitted. | roasted_poultry_liver_permission | no |
| `claim_yd_73_6_roasted_poultry_peel_stringency` | `YD 73:6` | Some say to peel a little around the liver in roasted poultry, but this is only a stringency. | roasted_poultry_peeling_stringency | no |
| `claim_yd_73_6_cooked_poultry_requires_sixty_against_liver` | `YD 73:6` | If the poultry was cooked with liver, it requires sixty against the liver. | cooked_poultry_sixty_against_liver_requirement | no |
| `claim_yd_73_6_attached_whole_liver_makes_poultry_neveilah` | `YD 73:6` | If a whole liver is attached to the poultry, the poultry becomes a forbidden piece and the rest of the pot needs sixty against the entire poultry. | attached_whole_liver_chaticha_neveilah | no |
| `claim_yd_73_6_attached_liver_piece_without_sixty_neveilah` | `YD 73:6` | The same applies when a piece of liver is attached to a piece of poultry and there is not sixty against it. | attached_liver_piece_without_sixty_neveilah | no |
| `claim_yd_73_6_detached_liver_pot_combines_to_nullify` | `YD 73:6` | If the liver is not attached, everything in the pot combines to nullify the liver, and if there is sixty in all, everything is permitted. | detached_liver_pot_combines_nullification | no |
| `claim_yd_73_6_liver_itself_forbidden` | `YD 73:6` | Nevertheless, the liver itself is forbidden, like the heart. | liver_itself_forbidden_after_cooking | no |
| `claim_yd_73_6_egg_stuffed_poultry_with_viscera_cooked_law` | `YD 73:6` | Poultry stuffed with eggs in which a heart or liver is found is treated as cooked; sixty is needed from the poultry excluding the stuffing, and without that everything is forbidden. | egg_stuffed_poultry_cooked_law | no |
| `claim_yd_73_6_meat_stuffed_without_congealed_eggs_roasted_law` | `YD 73:6` | If the poultry was stuffed with meat and there are no congealed eggs blocking the blood, it is treated as roasted. | meat_stuffed_poultry_roasted_law | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_6.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_6/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_6/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers roasted/cooked poultry, attached/detached liver, liver-itself, and stuffed-poultry outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms underspecified roasted/cooked/attached/detached/stuffed cases do not trigger outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates attached whole-liver stringency, detached-liver nullification, and meat-stuffed roasted-law treatment. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records roasted/cooked, attached/detached, pot/liver-itself, and stuffing exception boundaries. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_6/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_73/seif_6/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_6/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_6/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_6/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Roasted poultry with liver found is represented faithfully.
- [ ] Cooked poultry with liver is distinguished from roasted poultry.
- [ ] Attached whole liver and attached liver-piece cases are represented faithfully.
- [ ] Detached-liver pot-combines nullification is distinguished from attached-liver law.
- [ ] The liver-itself prohibition is distinguished from pot-content permission.
- [ ] Egg-stuffed cooked-law treatment is distinguished from meat-stuffed roasted-law treatment.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
```yaml
human_verdict:
  slice_id: "smicha86_u08_s73_seif_6"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
