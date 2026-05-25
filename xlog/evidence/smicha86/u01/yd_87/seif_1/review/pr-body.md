# Mistaber XLOG Human Validation PR

- Slice id: `smicha86_u01_s87_seif_1`
- Branch: `codex/xlog-goal-bundle`
- Commit for review: `latest branch revision`
- Lifecycle state: `awaiting_human`
- Related discussion: none
- Evidence manifest: `xlog/evidence/smicha86/u01/yd_87/seif_1/evidence-manifest.yaml`

## Human Reviewer Request

Please validate whether the encoded XLOG law faithfully represents `Shulchan Arukh, Yoreh De'ah 87:1`.
Approval is semantic approval of the law encoding at the commit listed above; merge still requires machine validation after approval.
All source material was fetched through Sefaria MCP.

## Sources From Sefaria MCP

| Source ref | MCP evidence file | Version or language notes | Used for claim ids |
| --- | --- | --- | --- |
| `Shulchan Arukh, Yoreh De'ah 87:1` | `xlog/evidence/smicha86/u01/yd_87/seif_1/sources/seif-text.json` | Hebrew: Ashlei Ravrevei, Lemberg 1888 | `claim_yd_87_1_torah_cooking`, `claim_yd_87_1_torah_eating`, `claim_yd_87_1_torah_benefit`, `claim_yd_87_1_cooked_condition`, `claim_yd_87_1_rabbinic_all_forms`, `claim_yd_87_1_rema_benefit_non_torah` |
| `Shulchan Arukh, Yoreh De'ah 87:1` | `xlog/evidence/smicha86/u01/yd_87/seif_1/sources/seif-translations.json` | English translations listed for reviewer aid | same |
| `Shulchan Arukh, Yoreh De'ah 87:1` | `xlog/evidence/smicha86/u01/yd_87/seif_1/sources/seif-links.json` | Commentary/link inventory | same |

## Legal Claim Table

| Claim id | Source ref | Claim summary | Encoding role | Needs escalation |
| --- | --- | --- | --- | --- |
| `claim_yd_87_1_torah_cooking` | `YD 87:1` | Torah source assigns meat-with-milk prohibition to cooking. | rule | no |
| `claim_yd_87_1_torah_eating` | `YD 87:1` | Torah source assigns meat-with-milk prohibition to eating. | rule | no |
| `claim_yd_87_1_torah_benefit` | `YD 87:1` | Torah source assigns meat-with-milk prohibition to benefit. | rule | no |
| `claim_yd_87_1_cooked_condition` | `YD 87:1` | Torah-level prohibition applies only through cooking. | condition | no |
| `claim_yd_87_1_rabbinic_all_forms` | `YD 87:1` | Rabbinic law prohibits meat-with-milk mixtures beyond Torah cooking form. | rule | no |
| `claim_yd_87_1_rema_benefit_non_torah` | `YD 87:1` | Rema permits benefit from mixtures not prohibited at Torah level. | exception | no |

## XLOG Encoding Summary

Changed files:

- `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_1.xlog`
- `xlog/scenarios/smicha86/u01/yd_87/seif_1/*.xlog`
- `xlog/evidence/smicha86/u01/yd_87/seif_1/**`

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
| `condition` | 2 | yes | auto_reuse | `grounding-ledger.yaml` |
| `normative_outcome` | 4 | yes | auto_reuse | `grounding-ledger.yaml` |

Encoded formulas and rules are in `xlog/programs/corpus/yoreh_deah/siman_87/smicha86_u01_s87_seif_1.xlog`.
The scenario files encode expected behavior with XLOG constraints; the validator does not check text strings in output.

## Ontology Grounding

Grounding ledger:

- `xlog/evidence/smicha86/u01/yd_87/seif_1/grounding-ledger.yaml`

New public ontology deltas:

- None.

## Validation Scenarios

| Scenario | Purpose | Validation model | Run evidence |
| --- | --- | --- | --- |
| positive | Cooked meat-with-milk produces cooking, eating, and benefit prohibitions. | XLOG constraints in scenario | `transcripts/positive.run.txt` |
| negative | Meat without milk produces no meat-with-milk outcome. | XLOG constraints in scenario | `transcripts/negative.run.txt` |
| boundary | Non-cooked benefit uses Rema benefit permission. | XLOG constraints in scenario | `transcripts/boundary.run.txt` |
| conflict | Non-cooked eating prohibition and non-cooked benefit permission remain authority-sensitive. | XLOG constraints in scenario | `transcripts/conflict.run.txt` |
| provenance | Source claims and rule-support facts are queryable. | XLOG constraints in scenario | `transcripts/provenance.run.txt` |

## Machine Validation Evidence

- Validation report: `xlog/evidence/smicha86/u01/yd_87/seif_1/validation-report.md`
- `xlog run` transcripts: `xlog/evidence/smicha86/u01/yd_87/seif_1/transcripts/*.run.txt`
- `xlog explain` evidence: `xlog/evidence/smicha86/u01/yd_87/seif_1/explain/*.json`
- Regression evidence: first XLOG corpus slice; no unrelated prior XLOG scenario changed
- Final artifact manifest: `xlog/evidence/smicha86/u01/yd_87/seif_1/evidence-manifest.yaml`

## Reviewer Checklist

- [ ] Source references are sufficient and came through Sefaria MCP.
- [ ] Legal claims match the cited source.
- [ ] XLOG rules encode the claims without adding unsupported assumptions.
- [ ] Authority, dispute, and exception handling are faithful where relevant.
- [ ] Ontology reuse is acceptable.
- [ ] Validation scenarios cover the meaningful cases.
- [ ] Evidence links are complete.

## Required Verdict

Paste one verdict block in a PR comment:

```yaml
human_verdict:
  slice_id: "smicha86_u01_s87_seif_1"
  commit: "latest"
  verdict: approved
  reviewer: "<github-handle>"
  reviewed_at: "<iso8601>"
```

Allowed verdicts:

- `changes_requested`
- `domain_escalation_required`
