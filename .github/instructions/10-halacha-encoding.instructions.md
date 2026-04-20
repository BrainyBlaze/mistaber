---
applyTo: "mistaber/dsl/**,mistaber/ontology/**,mistaber/corpus/**,.mistaber-artifacts/**"
---

# Mistaber — halacha encoding PR review instructions

These checks apply when a PR touches any halacha-encoding path. They implement the five-phase pipeline invariants from `CLAUDE.md` and the per-phase human review list from `docs/human-reviewer-checklist.md`.

## 1. Scope detection

Apply the full check set only if the PR diff contains new or modified files under at least one of:
- `mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll`
- `mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/**`

Otherwise, the PR is touching shared DSL / ontology infrastructure (not encoding a specific seif). Fall back to §10 "DSL / ontology infrastructure changes" only.

## 2. Required archived artifacts per encoded seif `[CRITICAL]`

For every new `mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/` directory in the diff, verify the following files are **all** present. Missing any one is `[CRITICAL]`.

```
mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/
├── corpus-report.md                 (Phase 1)
├── corpus-sources.yaml              (Phase 1)
├── corpus-chain.mermaid             (Phase 1)
├── encoding-decisions.yaml          (Phase 1 → updated in Phase 4)
├── encoding-report.md               (Phase 2)
├── validation-report.md             (Phase 3) — or validation-report-validate.md
├── review-package.md                (Phase 4)
└── tests/
    ├── scenario_pos_{siman}_{seif}.hll
    ├── scenario_neg_{siman}_{seif}.hll
    └── test_yd_{siman}_{seif}.py
```

Additionally, validate that **all five** phase validation reports are present somewhere in the diff (either archived under the seif dir, or left in `.mistaber-artifacts/` — CLAUDE.md allows either):

```
validation-report-corpus-prep.md
validation-report-hll-encode.md
validation-report-validate.md
validation-report-review.md
validation-report-commit.md
```

Each must contain `passed: true`. If any reports `passed: false`, block as `[CRITICAL]` — the commit phase requires all prior passes per the validator-gate hook.

Finally: `mistaber/corpus/corpus-manifest.yaml` must be updated in the diff with an entry for this seif. Missing: `[CRITICAL]`.

## 3. `encoding-decisions.yaml` structure `[CRITICAL]`

Required structure, verified statically:

- ≥1 decision of **each** of the four types: `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`. Missing any type: `[CRITICAL]`.
- Every decision has all of:
  - `id` matching `^ED-\d+-\d+-\d{3}$` (e.g. `ED-87-3-001`)
  - `type` from the four-type set
  - `confidence` ∈ {`definitive`, `probable`, `debatable`}
  - `practical_impact` (non-empty string)
  - `choice` (non-empty string)
  - `rationale` (non-empty string, ≥2 sentences of substantive text)
  - `alternatives` (list, ≥1 entry, each with `choice` and `not_chosen_because`)
  - `hll_refs` (list of rule IDs, ≥1 entry; may be empty only for pure boundary-case decisions, which must carry a `boundary_note` field instead)
  - `reviewed: true` — flag `[CRITICAL]` if any decision has `reviewed: false` or is missing the flag
  - `reviewed_at` ISO-8601 timestamp
- For every `id` in the YAML, the corresponding `@encoding_note("ED-…")` must appear at least once in the session's new `.hll` files.
- For every `hll_refs: [r_xxx, ...]` entry, each `r_xxx` must be defined by a `@rule(r_xxx)` block in the new `.hll` files.

## 4. HLL directive compliance `[IMPORTANT]`, `[CRITICAL]` when noted

For every new or modified `.hll` file under `mistaber/dsl/corpus/yd_*/`:

### 4a. File header `[IMPORTANT]`
- A `@world(<name>)` directive exists, OR each `@rule(...)` block carries an explicit `scope(<id>, <world>).` fact. Missing world scoping: `[CRITICAL]`.

### 4b. Every rule block `[CRITICAL]`
A "rule block" is every `@rule(<id>)` directive. Each must have:
- `@makor([<source>, ...])` with ≥1 entry; each entry must match one of the known source-citation forms:
  - `sa("yd:<siman>:<seif>")` — Shulchan Aruch reference
  - `torah("<book>:<ch>:<v>")` — Torah reference
  - `talmud("<tractate>:<daf>")` — Talmud reference
  - commentator reference: `shach("yd:…")`, `taz("yd:…")`, `beit_yosef("yd:…")`, `darkei_moshe("yd:…")`, `gra("yd:…")`, `aruch_hashulchan("yd:…")`, `yalkut_yosef("yd:…")`
  - A raw string literal IS acceptable if the intent is clear, but prefer the typed forms.
- `@madrega(<level>)` with `<level>` ∈ {`d_oraita`, `d_rabanan`, `minhag`, `sakana`, `custom_<name>` for documented exceptions}.

Missing either: `[CRITICAL]` — this is enforced by the `encoding-validator` subagent on phase transitions; a PR that slips past means the agent bypassed validation.

### 4c. Every new predicate, sort, enum `[CRITICAL]`
- Every predicate that appears in any rule head in the new `.hll` files and is not already declared in `mistaber/dsl/vocabulary/base.yaml` (check pre-existing entries) must have an `@declare(name, [arg_sorts], hebrew="…", english="…")` directive in the same file.
- Every new sort introduced: `@sort(name, <domain>, "<description>")` where `<domain>` ∈ {`physical`, `normative`, `classification`, `temporal`, `meta`}.
- Every new enumeration: `@enum(name, [val, val, ...])`.

Missing: `[CRITICAL]`. Without these, the predicate never reaches `base.yaml` → never reaches `meta.lp` → dashboard viz silently drops the node.

### 4d. `@encoding_note` cross-references `[IMPORTANT]`
Every `@encoding_note` in new corpus `.hll` files **should** begin with a decision id and colon: `@encoding_note("ED-{siman}-{seif}-{NNN}: <rationale>")`. If the rationale is general (not tied to a specific decision), a plain-text `@encoding_note("…")` is acceptable — flag as `[IMPORTANT]` and ask whether this should be linked to a decision.

If the note references `ED-...` but the id does not appear in the decisions YAML, `[CRITICAL]`.

### 4e. Rule-id uniqueness `[CRITICAL]`
Every `@rule(<id>)` id must be unique within `mistaber/dsl/**`. If the new file declares a `@rule(r_xxx)` that already exists elsewhere in the repository (check via diff + base state), `[CRITICAL]`.

## 5. DSL-first regeneration consistency `[CRITICAL]`

An encoding-session PR should only touch `mistaber/ontology/**.lp`, `mistaber/dsl/vocabulary/base.yaml`, and `mistaber/ontology/meta.lp` as **regeneration output** from changes in `mistaber/dsl/**.hll`.

Flag `[CRITICAL]` when:
- `mistaber/ontology/corpus/yd_*/seif_*.lp` changes are not accompanied by changes in the corresponding `mistaber/dsl/corpus/yd_*/seif_*.hll` source.
- `mistaber/ontology/meta.lp` changes without any new directive in `mistaber/dsl/**` (`@declare`/`@sort`/`@enum`/`@world_def`/`@interprets`) — `meta.lp` is fully derived from `base.yaml`, which is derived from directives.
- `mistaber/dsl/vocabulary/base.yaml` has hand-edited entries (new worlds, sorts, predicates) without corresponding directives in the diff. `base.yaml` is auto-generated by the `YAMLMerger` step of `python -m mistaber.dsl.build`.

Flag `[IMPORTANT]` as a sanity note when:
- The new `.lp` file contains rule IDs that don't match any `@rule(<id>)` in its source `.hll`. This indicates the file was either hand-edited or compiled from a different source.

## 6. Machloket coverage `[IMPORTANT]`

If any `encoding-decisions.yaml` decision has `confidence: debatable` or its `rationale` mentions "machloket" / "מחלוקת" / "dispute" / disagreement between authorities, OR if the HLL introduces `override(…)` or `overridden(…)` facts, then the diff must contain encoding for **both** (or all) disputing positions. Accept:

- Paired `asserts(<worldA>, <prop>)` + `asserts(<worldB>, <counter_prop>)`, OR
- `asserts(<worldA>, <prop>)` + an `override(<worldB>, <prop>, <replacement>)`, OR
- A decision rationale explicitly stating "only worldA takes a position; worldB is silent, inheriting via Kripke" — in which case confirm no `asserts(<worldB>, ...)` contradicts the inheritance.

When none of the three patterns fits, flag `[IMPORTANT]` with: `Decision ED-X-Y-NNN flags machloket but only one position is encoded. Either add the counter-position or update the decision rationale to document why the other side is silent.`

## 7. `@show` directive hygiene in scenarios

Apply to every `scenario_{pos,neg}_{siman}_{seif}.hll` in the diff.

### 7a. Required directives `[CRITICAL]` for `holds/2`, `[IMPORTANT]` for the rest

- `@show(holds/2)` — **missing is `[CRITICAL]`**. Without it, the analysis output is dominated by internal ontology atoms and the reviewer cannot confirm the encoding fires.
- `@show(asserts/2)` — `[IMPORTANT]`. Distinguishes direct assertion from inherited-only.
- `@show(holds_via/3)` — `[IMPORTANT]`. Reveals `asserted` / `endorsed` / `inherited(<parent>)` provenance.
- One `@show(<helper>/N)` per new helper predicate introduced by the PR (derived from the set of new `@declare` directives) — `[IMPORTANT]` per missing helper.

### 7b. Context-dependent directives `[IMPORTANT]` when applicable

- `@show(overridden/2)` and `@show(override/3)` — required if the HLL introduces any `override(...)` fact or the decisions YAML flags machloket.
- `@show(sakana/1)` — required if any rule head uses `sakana`.
- `@show(heter/2)`, `@show(forbidden/4)` / `@show(permitted/4)` / the issur arity in use — required when the rules use them.
- `@show(holding_strength/3)` — required if the rationale invokes strong vs moderate provenance.

### 7c. Forbidden directives `[NIT]`

Scenario inputs should not be projected — they clutter the trace without adding inference evidence:

- `@show(food/1)`, `@show(is_food/1)`
- `@show(mixture/1)`
- `@show(contains/2)`
- `@show(food_type/2)` / `@show(food_cat/2)`

## 8. xclingo / `explain` interpretability evidence `[IMPORTANT]`

Every principal `holds(...)` that the PR's encoding introduces must have a derivation trace captured in the diff. Copilot verifies statically by grep against `validation-report-validate.md` and the archived review package.

### 8a. Evidence required

For each `asserts(<world>, <prop>)` introduced in new `.hll` files, exactly one of the following must be present in `validation-report-validate.md` OR in `review-package.md` OR asserted on in `test_yd_{siman}_{seif}.py`:

- **Textual `explain` output**: a block starting with `explanation:` or using the xclingo tree syntax (`└──`, `├──`, `│`) that contains:
  - at least one `holds_via(` reference
  - at least one `asserts(` or `endorses(` reference
  - at least one `@rule(<id>)` id that is defined by a rule block in the PR's new HLL (i.e. not fabricated from another encoding)
  - at least one `@makor` citation matching the rule's makor line
- **Command log**: a line matching `mistaber --ontology \S+ explain "holds\(.+\)" --world \S+ --facts "…"` in the report body, with the command's `world` matching the asserting world from the HLL.
- **Test assertion**: the Python test file calls `engine.explain(atom, world=...)` for this claim and asserts on `result["derivation"]` or `result["tree"]` or `result["raw_output"]`.

Missing: `[IMPORTANT]` per uncovered assertion, with remediation: `Add xclingo derivation output for <asserts form> to validation-report-validate.md, or assert on engine.explain(...) in test_yd_{siman}_{seif}.py.`

### 8b. Kripke inheritance trace `[IMPORTANT]`

If the HLL introduces a rule whose output is expected to propagate to child worlds via `accessible/2` (i.e. the seif's behaviour differs in parent vs. child), the validation report should contain at least one `explain` run in a **child** world showing `holds_via(inherited(<parent>), …)` with `accessible(<child>, <parent>)` as a branch. This confirms the Kripke edge is actually firing — not a latent bug where the child world is silently re-asserting.

### 8c. Override trace `[IMPORTANT]`

If the HLL introduces an `override(<w>, <prop>, <replacement>)`, the validation report should contain:
- An `explain` on the **overridden** atom in the overriding world returning the literal string `No derivation trace available` (or equivalent empty tree). This confirms the override is actually blocking inheritance.
- An `explain` on the `overridden(<prop>, <w>)` atom showing the override rule firing — confirms the override mechanism is wired and visible.

## 9. `holding_strength` sanity `[IMPORTANT]`

If `validation-report-validate.md` shows a `holding_strength(strong, <prop>, <w>)` atom for a world `<w>` that has **no** `asserts(<w>, <prop>)` or `endorses(<w>, <prop>)` line in the new HLL, that's an encoding bug — `strong` is reserved for direct assertion. `moderate` is expected for inherited-from-direct-parent. Flag `[IMPORTANT]` with: `holding_strength(strong, ...) for <w> but no direct asserts(<w>, ...) in the HLL. This likely indicates a rule scope or world_def error — please verify the strength calculation matches the provenance.`

## 10. DSL / ontology infrastructure changes (no specific seif in the diff)

If the PR touches `mistaber/dsl/**` or `mistaber/ontology/**` without a new seif, it's infrastructure (grammar, schema, base facts, engine rules). Apply only these:

- If `mistaber/dsl/grammar.lark` or `mistaber/dsl/compiler/**` changes: the PR must include new or updated tests under `tests/dsl/**` exercising the change. Missing tests: `[CRITICAL]`.
- If `mistaber/dsl/worlds/**`, `mistaber/dsl/schema/**`, or `mistaber/dsl/base/**` changes: the regenerated `mistaber/ontology/**` and `mistaber/dsl/vocabulary/base.yaml` must be part of the same commit. Diff should not show `dsl/` changes without their corresponding compiled artifacts. Missing: `[CRITICAL]`.
- If the change introduces a new predicate / sort / enum / world but lacks a corresponding test in `tests/dsl/test_build_pipeline.py` or similar: `[IMPORTANT]` — add a regression test so the registry presence is pinned.

## 11. What NOT to flag in encoding PRs

In addition to the `00-base` NOT-flag list:

- Hebrew / Russian text inside `@encoding_note` rationales or decision YAML — authoritative.
- Hebrew / Russian / other-script branch names and session names (worktree paths use them).
- The `corpus-report.md` content — it's the agent's source digest, not code. Only flag if it's empty / truncated / clearly missing expected sections.
- The exact wording of a decision's `rationale` — flag structural issues, not prose quality.
- Line-by-line `.lp` output. Review the `.hll` source; the compiler output is machine-generated.
