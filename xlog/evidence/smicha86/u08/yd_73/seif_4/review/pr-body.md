# Mistaber XLOG Human Validation PR
- Slice id: `smicha86_u08_s73_seif_4`
- Branch: `encode/smicha86/u08/yd-73/seif-4`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u08/yd_73/seif_4/evidence-manifest.yaml`
## Human Reviewer Request
Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 73:4`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
## Sources From Sefaria MCP
| source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 73` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/siman-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888; fetched through Sefaria MCP | all `claim_yd_73_4_*` ids |
| `Shulchan Arukh, Yoreh De'ah 73:4` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/seif-text.json` | Hebrew source fetched through Sefaria MCP | same |
| `Shulchan Arukh, Yoreh De'ah 73:4` | `xlog/evidence/smicha86/u08/yd_73/seif_4/sources/seif-translations.json` | Translation payload fetched through Sefaria MCP | claim comprehension note |
## Legal Claim Table
| Claim id | source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_73_4_top_open_oven_liver_below` | `YD 73:4` | Mechaber requires liver below meat, not above it, when roasting liver with meat in a top-open Talmudic-style oven. | top_open_oven_liver_placement | no |
| `claim_yd_73_4_top_open_oven_bedieved_permitted` | `YD 73:4` | The top-open oven arrangement is permitted after the fact. | top_open_oven_bedieved_permission | no |
| `claim_yd_73_4_spit_lchatchila_forbidden_even_below` | `YD 73:4` | Mechaber forbids initially roasting liver with meat on spits by the fire even when the liver is below. | spit_lchatchila_restriction | no |
| `claim_yd_73_4_rema_salted_liver_permitted_even_above` | `YD 73:4` | Rema permits roasting salted liver with meat even above the meat because salting reduced its blood. | salted_liver_exception | no |
## XLOG Encoding Summary
Changed files:
- `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_4.xlog`
- `xlog/scenarios/smicha86/u08/yd_73/seif_4/*.xlog`
- `xlog/evidence/smicha86/u08/yd_73/seif_4/**`
- `xlog/goal-ledger.yaml`

Public predicates used:
| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | --- | --- | --- | --- |
| `source_ref`, `source_claim`, `supports_claim` | mixed | provenance predicates | auto_reuse | `grounding-ledger.yaml` |
| `authority`, `world`, `holds_in` | mixed | authority/world predicates | auto_reuse | `grounding-ledger.yaml` |
| `legal_category`, `condition`, `normative_outcome` | mixed | legal modeling predicates | auto_reuse | `grounding-ledger.yaml` |
| `conflict`, `exception_to` | mixed | dispute and boundary predicates | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_73/smicha86_u08_s73_seif_4.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator records `xlog run` and `xlog explain` status.
## Validation Scenarios
| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Verifies top-open oven placement, bedieved permission, spit lchatchila restriction, and salted-liver permission. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Verifies watched outcomes do not trigger for liver above meat lchatchila in the top-open oven or for spit-roasting meat without liver. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Verifies salted liver above meat on a spit produces the Rema permission and not the unsalted-liver spit restriction. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Verifies conflicts and exception_to facts between Mechaber restrictions and the Rema salted-liver exception. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source ref, claims, supports, and authority-world facts are present and constrained. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |
## Machine Validation Evidence
- Validation report: `xlog/evidence/smicha86/u08/yd_73/seif_4/validation-report.md`
- Red pilot before implementation: `xlog/evidence/smicha86/u08/yd_73/seif_4/pilot-red.txt`
- `xlog run` transcripts: `xlog/evidence/smicha86/u08/yd_73/seif_4/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u08/yd_73/seif_4/explain/*.json`
- Regression evidence: prior slice `qa-run.yaml` artifacts under `xlog/evidence/smicha86/u08/yd_73/seif_4/regression/`
- Regression summary: `xlog/evidence/smicha86/u08/yd_73/seif_4/regression-summary.yaml`
- Regression result: 150 target prior slices, 150 passed, 0 failed, 0 missing.
- Final artifact manifest: `xlog/evidence/smicha86/u08/yd_73/seif_4/evidence-manifest.yaml`
## Reviewer Checklist
- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] The top-open oven liver placement rule is faithful.
- [ ] The top-open oven bedieved permission is faithful.
- [ ] The spit lchatchila restriction is faithful and properly bounded to unsalted liver.
- [ ] The Rema salted-liver permission is faithful.
- [ ] The conflict and exception relationships are acceptable.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.
## Required Verdict
Paste one verdict block in a PR comment:
human_verdict:
  slice_id: "smicha86_u08_s73_seif_4"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
Allowed verdicts:
- `changes_requested`
- `domain_escalation_required`
