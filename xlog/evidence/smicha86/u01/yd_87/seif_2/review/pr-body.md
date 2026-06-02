# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_2`
- Branch: `encode/smicha86/u01/yd-87/seif-2`
- Commit for review: `current PR head after this evidence refresh`
- Lifecycle state: `awaiting_human_after_commentary_second_pass`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_2/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the second-pass XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:2` after commentary and upstream source-chain expansion.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP; no direct HTTP source retrieval or manual source transcription was used.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Used for claim ids |
| --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:2` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/seif-text.json` | `claim_yd_87_2_included_species`, `claim_yd_87_2_any_milk_source`, `claim_yd_87_2_common_case` |
| `Shulchan Arukh, Yoreh De'ah 87:2` links | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/seif-links.json` | selection input only |
| `Kaf HaChayim on Shulchan Arukh, Yoreh De'ah 87:17:1` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/kaf_hachayim_on_shulchan_arukh_yoreh_deah_87_17_1.json` | `claim_yd_87_2_kaf_non_nursing_milk_included` |
| `Beur HaGra on Shulchan Arukh, Yoreh De'ah 87:4` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/beur_hagra_on_shulchan_arukh_yoreh_deah_87_4.json` | `claim_yd_87_2_gra_no_milk_distinction_source` |
| `Be'er HaGolah on Shulchan Arukh, Yoreh De'ah 87:3` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/beer_hagolah_on_shulchan_arukh_yoreh_deah_87_3.json` | `claim_yd_87_2_beer_hagolah_chullin_source_chain` |
| `Chullin 103b:16` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/chullin_103b_16.json` | `claim_yd_87_2_chullin_all_meat_fish_locust_boundary` |
| `Chullin 104a:7` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/chullin_104a_7.json` | `claim_yd_87_2_chullin_fish_locust_excluded` |
| `Chullin 113b:2` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/chullin_113b_2.json` | `claim_yd_87_2_chullin_gdi_includes_domestic_species` |
| `Mishneh Torah, Forbidden Foods 9:3` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/mishneh_torah_forbidden_foods_9_3.json` | `claim_yd_87_2_rambam_pure_domestic_scope`, `claim_yd_87_2_non_kosher_species_not_torah` |
| `Mishneh Torah, Forbidden Foods 9:4` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/mishneh_torah_forbidden_foods_9_4.json` | `claim_yd_87_2_wild_fowl_not_torah_but_rabbinic`, `claim_yd_87_2_wild_fowl_cooking_benefit_permitted` |
| `Mishneh Torah, Forbidden Foods 9:5` | `xlog/evidence/smicha86/u01/yd_87/seif_2/sources/linked/mishneh_torah_forbidden_foods_9_5.json` | `claim_yd_87_2_fish_locust_excluded` |

Linked-source triage and skipped-source reasons are recorded in `xlog/evidence/smicha86/u01/yd_87/seif_2/linked-source-selection.yaml`.

## Second-Pass Changes

First-pass outcomes are recorded in `xlog/evidence/smicha86/u01/yd_87/seif_2/second-pass-outcomes.yaml`.

| First-pass item | Outcome | Second-pass change |
| --- | --- | --- |
| `claim_yd_87_2_included_species` / `rule_yd_87_2_included_species` | refined | Preserved ox/sheep/goat inclusion and added Rambam/Chullin-backed non-kosher, wild/fowl, and fish/locust boundaries. |
| `claim_yd_87_2_any_milk_source` / `rule_yd_87_2_any_milk_source` | refined | Preserved mother/other-milk inclusion and added Gra/Kaf HaChayim source-chain support for milk-source scope. |
| `claim_yd_87_2_common_case` / `rule_yd_87_2_common_case` | preserved | Kept as source-rationale provenance and strengthened by Rambam and Be'er HaGolah source-chain evidence. |

New second-pass rules:

- `rule_yd_87_2_non_kosher_species_boundary`
- `rule_yd_87_2_non_kosher_cooking_benefit_boundary`
- `rule_yd_87_2_wild_meat_boundary`
- `rule_yd_87_2_fowl_boundary`
- `rule_yd_87_2_wild_fowl_rabbinic_eating`
- `rule_yd_87_2_wild_fowl_cooking_benefit_permission`
- `rule_yd_87_2_fish_locust_permitted`
- `rule_yd_87_2_non_nursing_milk_included`

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_2_included_species` | `YD 87:2` | The word kid is not specific; ox, sheep, and goat are included. | rule | no |
| `claim_yd_87_2_any_milk_source` | `YD 87:2` | Mother's milk and other animal milk are both included. | rule | no |
| `claim_yd_87_2_common_case` | `YD 87:2` | The verse speaks in the common case. | source rationale | no |
| `claim_yd_87_2_rambam_pure_domestic_scope` | `Rambam 9:3` | Torah-level scope is pure domesticated meat with pure domesticated milk. | upstream support | no |
| `claim_yd_87_2_non_kosher_species_not_torah` | `Rambam 9:3` | Non-kosher meat or milk is outside Torah-level meat-with-milk liability. | boundary | no |
| `claim_yd_87_2_wild_fowl_not_torah_but_rabbinic` | `Rambam 9:4` | Wild animal and fowl are not Torah-level; eating is rabbinically prohibited. | boundary | no |
| `claim_yd_87_2_wild_fowl_cooking_benefit_permitted` | `Rambam 9:4` | Cooking/benefit for wild animal or fowl with milk is permitted. | boundary | no |
| `claim_yd_87_2_fish_locust_excluded` | `Rambam 9:5` | Fish and locusts are permitted with milk. | boundary | no |
| `claim_yd_87_2_kaf_non_nursing_milk_included` | `Kaf HaChayim 87:17:1` | Non-nursing goat milk near birthing remains included. | boundary | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_2.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_2/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_2/**`

Public predicates used:

| Predicate | Arity | Canonical catalog entry | Grounding decision | Evidence |
| --- | ---: | --- | --- | --- |
| `source_ref` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `source_claim` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `supports_claim` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `authority` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `world` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `holds_in` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |
| `item` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `food` | 1 | yes | auto_reuse | `grounding-ledger.yaml` |
| `legal_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `food_category` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `contains` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |
| `conflict` | 3 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_2.xlog`.
Scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Ox meat with non-mother animal milk is included. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Included meat without animal milk does not trigger this seif. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Commentary/upstream boundaries for non-nursing milk, non-kosher species, wild/fowl, fish, and locusts. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Selected source chain contains no authority conflict for this seif. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Primary and linked source claims plus rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_2/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_2/transcripts/*.run.txt`
- `xlog explain --format json` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_2/explain/*.json`
- Source-chain selection: `xlog/evidence/smicha86/u01/yd_87/seif_2/linked-source-selection.yaml`
- Source claims: `xlog/evidence/smicha86/u01/yd_87/seif_2/source-claims.yaml`
- First-pass outcome ledger: `xlog/evidence/smicha86/u01/yd_87/seif_2/second-pass-outcomes.yaml`
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_2/evidence-manifest.yaml`

Direct scenario rows: positive 2, negative 0, boundary 13, conflict 0, provenance 34.

## Reviewer Checklist

- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Major linked sources were selected deliberately and skipped sources have reasons.
- [ ] Legal claims match the cited primary and linked sources.
- [ ] Every first-pass claim/rule has a second-pass outcome.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u01_s87_seif_2"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `approved`
- `changes_requested`
- `domain_escalation_required`
