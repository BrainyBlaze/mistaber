# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s69_seif_7`
- Branch: `encode/smicha86/u08/yd-69/seif-7-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_69/seif_7/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/221
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 69:7`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 69` | `xlog/evidence/smicha86/u08/yd_69/seif_7/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 69 |
| `Shulchan Arukh, Yoreh De'ah 69:7` | `xlog/evidence/smicha86/u08/yd_69/seif_7/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 69:7 claim ids |
| `Shulchan Arukh, Yoreh De'ah 69:7` | `xlog/evidence/smicha86/u08/yd_69/seif_7/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_69_7_remove_salt_before_rinsing_vessel` | `YD 69:7` | Mechaber requires removing the surface salt, by shaking it off or rinsing, before placing salted meat in the rinsing vessel. | post_salting_surface_salt_removal | no |
| `claim_yd_69_7_two_rinses_and_vessel_between` | `YD 69:7` | Mechaber requires two final rinses after salting, with the vessel rinsed between the two rinses. | post_salting_two_rinse_process | no |
| `claim_yd_69_7_rema_three_rinse_custom` | `YD 69:7` | Rema records the initial custom to rinse salted meat three times. | three_rinse_custom | no |
| `claim_yd_69_7_rema_preclean_two_rinses_counts_three` | `YD 69:7` | Rema treats pre-rinsing or shaking off salt followed by two rinses as equivalent to three rinses. | three_rinse_equivalence | no |
| `claim_yd_69_7_rema_water_first_three_rinses` | `YD 69:7` | Rema records the custom path of placing water in the vessel before the meat and then rinsing three times. | water_first_three_rinse_path | no |
| `claim_yd_69_7_rema_abundant_first_water` | `YD 69:7` | Rema says the first rinse should ideally use abundant water to weaken the salt potency in the brine. | abundant_first_rinse_water | no |
| `claim_yd_69_7_rema_fruit_juice_rinse_permitted` | `YD 69:7` | Rema permits rinsing salted meat in fruit juice; water is not specifically required. | fruit_juice_rinse_medium | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_7.xlog`
- `xlog/scenarios/smicha86/u08/yd_69/seif_7/*.xlog`
- `xlog/evidence/smicha86/u08/yd_69/seif_7/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome`, `exception_to`, `conflict` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_69/smicha86_u08_s69_seif_7.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Source-matching post-salting rinse cases produce Mechaber salt-removal and two-rinse outcomes plus Rema three-rinse, water-first, abundant-first-water, and fruit-juice outcomes. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Cases missing meat, post-salting, final-rinsing, vessel-between-rinses, or fruit-juice context do not trigger YD 69:7 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Distinguishes the Mechaber two-rinse path, Rema preclean-plus-two equivalence, Rema water-first three-rinse path, and fruit-juice permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records the Rema preclean-plus-two-rinses equivalence boundary against the ordinary three-rinse custom. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, support facts, exception fact, conflict fact, and condition facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_69/seif_7/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_69/seif_7/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_69/seif_7/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_69/seif_7/explain/*.json`
- Runtime note: current `xlog run --stats` evidence shows the local union/materialization path dominates runtime for this slice's scenarios.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_69/seif_7/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claim without adding unsupported assumptions.
- [ ] The salt-removal-before-vessel requirement is faithful.
- [ ] The two-rinse and vessel-between-rinses requirement is faithful.
- [ ] The Rema three-rinse custom and preclean-plus-two equivalence are faithful.
- [ ] The water-first three-rinse path and abundant-first-water recommendation are faithful.
- [ ] The fruit-juice rinse permission and water-not-required outcome are faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s69_seif_7"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
