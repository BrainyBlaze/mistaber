# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s70_seif_2`
- Branch: `encode/smicha86/u08/yd-70/seif-2-refresh`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_70/seif_2/evidence-manifest.yaml`
- Review PR: https://github.com/BrainyBlaze/mistaber/pull/237
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 70:2`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 70` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/siman-text.json` | Hebrew context fetched through Sefaria MCP | context for siman 70 |
| `Shulchan Arukh, Yoreh De'ah 70:2` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | all YD 70:2 claim ids |
| `Shulchan Arukh, Yoreh De'ah 70:2` | `xlog/evidence/smicha86/u08/yd_70/seif_2/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP; Hebrew source is primary | claim comprehension note |
## Legal Claim Table
| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_70_2_fish_poultry_forbidden_cases` | `YD 70:2` | The fish/poultry salting concern applies when both are salted or when salted poultry is with unsalted fish. | fish_poultry_forbidden_cases | no |
| `claim_yd_70_2_salted_fish_unsalted_poultry_permitted` | `YD 70:2` | Salted fish placed with unsalted poultry is permitted without klipah, whether adjacent or stacked. | salted_fish_unsalted_poultry_permitted | no |
| `claim_yd_70_2_rema_fish_on_top_permitted` | `YD 70:2` | Rema permits fish placed above poultry even when salted together, because blood does not move upward. | rema_fish_on_top_permitted | no |
| `claim_yd_70_2_rema_after_poultry_salting_time_permitted` | `YD 70:2` | Rema permits fish placed near poultry after the poultry completed the required salting time, even when both are salty. | rema_after_poultry_salting_time_permitted | no |
| `claim_yd_70_2_rema_fish_in_meat_salting_vessel_permitted` | `YD 70:2` | Rema permits fish salted in a meat-salting vessel because salting does not transfer vessel blood. | rema_fish_in_meat_salting_vessel_permitted | no |
| `claim_yd_70_2_rema_washed_fish_boundary` | `YD 70:2` | Rema limits the unsalted-fish prohibition to fish that already expelled blood and was washed. | rema_washed_fish_boundary | no |
| `claim_yd_70_2_rema_never_salted_fish_permitted` | `YD 70:2` | Rema permits never-salted fish with salted poultry because its own later blood expulsion will remove absorbed poultry blood. | rema_never_salted_fish_permitted | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_2.xlog`
- `xlog/scenarios/smicha86/u08/yd_70/seif_2/*.xlog`
- `xlog/evidence/smicha86/u08/yd_70/seif_2/**`
- `xlog/goal-ledger.yaml`
Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `item`, `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `exception_to`, `conflict` | mixed | boundary predicates | auto_reuse | `grounding-ledger.yaml` |
Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_70/smicha86_u08_s70_seif_2.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Covers forbidden cases, status reversal permission, Rema placement/timing/vessel permissions, and fish-status boundary. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Confirms incomplete and out-of-scope cases do not trigger YD 70:2 outcomes. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Separates washed fish from never-salted fish, salted-fish/unsalted-poultry from salted-poultry/unsalted-fish, and fish-on-top from broad forbidden status. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Records placement, timing, and fish-status permissions as review-visible exceptions/conflicts. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source reference, claims, supports, representative conditions, exceptions, and conflicts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_70/seif_2/validation-report.md`
- RED pilot: `xlog/evidence/smicha86/u08/yd_70/seif_2/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_70/seif_2/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_70/seif_2/explain/*.json`
- Runtime note: current `xlog run --stats` evidence remains slice-local and does not assert WCOJ eligibility.
- Regression evidence: not run by this slice-local refresh; prior-slice regression evidence remains separate if required before merge.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_70/seif_2/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited Hebrew source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] The fish/poultry forbidden-case boundary is faithful.
- [ ] The salted-fish/unsalted-poultry permission is faithful.
- [ ] Rema's fish-on-top, timing, and vessel permissions are faithful.
- [ ] The washed-fish versus never-salted-fish boundary is faithful.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s70_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
