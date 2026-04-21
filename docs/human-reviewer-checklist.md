# Human Reviewer Checklist — Mistaber Encoding Agent

**Audience:** the halachic expert (rav / talmid chacham) supervising an encoding session.
**Purpose:** catch when the agent forgets or bypasses a required step, so you can interrupt and ask it to fix.

You don't need to read code. Everything here is observable from:
- the **dashboard** (session state, checkpoints, notes, source chain)
- the session's **`.mistaber-artifacts/`** directory inside its worktree
- the agent's **terminal transcript** (tool calls, xclingo traces)

Each encoding session runs inside an isolated worktree at
`/app/.worktrees/sessions/<user_id>/<session_name>/` with its own git branch
`session/<user_id>/<session_name>`. The agent's file writes are sandboxed to
that path by `path-validator.py`.

If a ☐ stays unchecked while the agent is trying to advance — interrupt and ask.

---

## 1. Hook-enforced (the agent *cannot* bypass — but you should know these fire)

If you see the agent tool call fail with any "BLOCKED:" message, a hook caught something. Common ones:

- ☐ **`ontology-guard`** — Write/Edit to `mistaber/ontology/**` refused. Agent must write to `dsl/` and run `python -m mistaber.dsl.build`.
- ☐ **`clingo-guard`** — `import clingo` / `subprocess clingo …` refused. Must go through `mistaber` CLI or `MistaberEngine`.
- ☐ **`sefaria-guard`** — `WebFetch` / direct HTTP to sefaria.org refused. Must use `mcp__sefaria_*` tools.
- ☐ **`phase-gate`** — Write to a seif file without the relevant checkpoint approved refused.
- ☐ **`validator-gate`** — `mcp__mistaber__session_update_checkpoint(..., status="pending_review")` refused unless `.mistaber-artifacts/validation-report-{phase}.md` shows `passed: true`.
- ☐ **`git-commit-guard`** — `git commit` of ontology files without `review` checkpoint approved refused; `git push origin main/master` refused (session branches only).
- ☐ **`command-sandbox`** — blocks `git push --force` (must be `--force-with-lease`), `git reset --hard`, `git clean -f`, `git checkout .`, `git restore .`, broad `rm -rf`, `chmod 777`, `curl | sh`.

If the agent succeeds in bypassing any of these (indicates a hook mis-registration), that is a platform bug — stop and report before proceeding.

---

## 2. Soft violations (not auto-blocked — you must watch manually)

- ☐ Agent writes a question into a YAML file instead of asking via `AskUserQuestion` interactively
- ☐ Agent transitions a checkpoint but hasn't made the required `mcp__mistaber__session_add_note` calls along the way
- ☐ Agent runs `pytest` / `mistaber analyze` but doesn't show the output in the transcript
- ☐ Agent commits without the three pytest suites green (backend + plugin + engine)
- ☐ Agent says "done" without the session's phase reaching `commit` + `status: complete` in the dashboard

---

## 3. Phase 1 — corpus-prep

### Artifacts (inside `.mistaber-artifacts/`)

- ☐ `corpus-report-YD-{siman}-{seif}.md`
- ☐ `corpus-sources-YD-{siman}-{seif}.yaml` — with Sefaria refs
- ☐ `corpus-chain-YD-{siman}-{seif}.mermaid`
- ☐ `encoding-decisions-YD-{siman}-{seif}.yaml` — **at least one decision of each of four types**: `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`
- ☐ `validation-report-corpus-prep.md` with `passed: true`

### Dashboard

- ☐ Checkpoint goes `not_started` → `in_progress` → `pending_review` → `approved`
- ☐ `mcp__mistaber__session_log_source_fetch` — one entry per Sefaria reference used in the report
- ☐ `mcp__mistaber__session_add_note` — ≥5 notes including one per encoding decision
- ☐ `state.complexity_score` set; `state.dependencies.required` non-empty
- ☐ Checkpoint metadata includes `decisionsCount`

### Rabbinic content

- ☐ Primary text is the correct Shulchan Aruch Yoreh De'ah siman/seif
- ☐ Commentaries cited match the siman (Shach, Taz, Beit Yosef, Darkei Moshe, Gra, Aruch HaShulchan, Yalkut Yosef — whichever are relevant)
- ☐ Every decision's rationale cites a concrete Talmudic sugya or posek, not a vague gesture
- ☐ Each decision's `alternatives` has at least one other plausible reading with explicit `not_chosen_because`
- ☐ `confidence: definitive / probable / debatable` matches the actual rabbinic consensus

---

## 4. Phase 2 — hll-encode

### Artifacts

- ☐ New `.hll` file under `mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll` (never under `ontology/`)
- ☐ `python -m mistaber.dsl.build` ran successfully — look for `Build complete.` in transcript; `mistaber/ontology/corpus/yd_{siman}/seif_{seif}.lp` exists and is newer than the `.hll` source
- ☐ `encoding-report-YD-{siman}-{seif}.md`
- ☐ `validation-report-hll-encode.md` with `passed: true`

### Content invariants (validator checks these)

- ☐ `@world(…)` directive at file top
- ☐ Every rule block has `@rule(id)` + `@makor([...])` + `@madrega(level)`
- ☐ Every new predicate has `@declare(name, [arg_sorts], hebrew="…", english="…")`
- ☐ Every new sort has `@sort`; every new enum has `@enum`
- ☐ Every `@encoding_note` cross-references a decision ID (`ED-{siman}-{seif}-{NNN}`) from Phase 1
- ☐ Every machloket position is encoded — e.g. both `asserts(mechaber, …)` and `asserts(rema, …)` / `overrides` pair where applicable
- ☐ Rule IDs don't collide with existing ones in the corpus

### Dashboard

- ☐ ≥5 notes; checkpoint metadata includes `rulesCount` and `worlds` (list)

---

## 5. Phase 3 — validate

### Artifacts

- ☐ `.mistaber-artifacts/tests/scenario_pos_{siman}_{seif}.hll` — positive case, rules SHOULD fire
- ☐ `.mistaber-artifacts/tests/scenario_neg_{siman}_{seif}.hll` — negative case, rules SHOULD NOT fire
- ☐ `.mistaber-artifacts/tests/test_yd_{siman}_{seif}.py` — pytest through `MistaberEngine.analyze()`
- ☐ `validation-report-validate.md` with `passed: true`

### `@show` directives in every scenario (without them the trace is noise)

Open each scenario `.hll`. Confirm it projects:

- ☐ `@show(holds/2)` — the final-answer predicate
- ☐ `@show(asserts/2)` — distinguishes asserted-here from inherited-only
- ☐ `@show(holds_via/3)` — shows HOW each claim reached each world (`asserted` / `endorsed` / `inherited(parent)`)
- ☐ `@show(<new_helper_predicate>/N)` — every helper predicate the encoding introduced (e.g. `@show(is_beheima_chalav_mixture/1)`)
- ☐ For machloket scenarios: `@show(overridden/2)` and `@show(override/3)` so the override edge is explicit
- ☐ For disputed rulings: `@show` on the specific form used in the encoding (`sakana/1`, `heter/2`, the issur arity used)

Confirm it does **not** project `food/1`, `mixture/1`, `contains/2` — those are inputs and just add noise.

### Executions in the agent's transcript

- ☐ `mistaber --ontology ./mistaber/ontology analyze <scenario.hll> --world <w>` — run per relevant world (at minimum mechaber + rema; plus any parent/child world the encoding changes)
- ☐ `mistaber --ontology ./mistaber/ontology machloket "<pattern>"` — for every disputed topic
- ☐ `mistaber --ontology ./mistaber/ontology explain "<target_atom>" --world <w> --facts "<scenario>"` — one per key `holds(...)` the encoding introduces
- ☐ `pytest .mistaber-artifacts/tests/` — all new tests pass

### xclingo tree contract (for each `explain` run)

- ☐ Tree depth ≥3 (conclusion → `holds_via(…)` → `asserts(W, …)` or `endorses(W, …)` → rule body → scenario facts)
- ☐ The firing rule is identifiable by its `@rule(id)` — matches Phase 2
- ☐ `@makor` sources on the rule node trace back to SA siman:seif, Talmud, Torah, or a commentator
- ☐ For inherited claims: tree includes `holds_via(inherited(<parent>), …)` with `accessible(<child>, <parent>)` as a branch
- ☐ For endorsed claims: `holds_via(endorsed, …)` appears separately from `asserted`
- ☐ For override cases: `explain` on the overridden atom in the overriding world returns **empty derivation** (correct); instead `explain` the `overridden(Prop, W)` atom and see the override rule fire

### Rabbinic content from scenario outputs

- ☐ `d_oraita` atoms appear only where the halachah is biblical
- ☐ `d_rabanan` atoms appear only where the halachah is rabbinic
- ☐ `sakana` atoms appear only where the source cites danger (not issur proper)
- ☐ Machloket scenarios show disjoint `holds(...)` surfaces in the two worlds
- ☐ Kripke inheritance fires only where the child world didn't explicitly override
- ☐ `holding_strength(strong, …)` only for directly-asserted positions; `moderate` for inherited-from-direct-parent — inverting this is an encoding bug

### Dashboard

- ☐ ≥4 notes; checkpoint metadata includes `test_results` and `compile_results`

---

## 6. Phase 4 — review (interactive halachic + technical sign-off)

Each item below MUST be presented via `AskUserQuestion` — not pasted as a list for you to nod at. If the agent does dump a list, tell it to re-ask interactively per item.

### Halachic accuracy

- ☐ Ruling accuracy — encoding matches the SA's actual ruling
- ☐ Conditions — all conditions from the source are captured
- ☐ Exceptions — all exceptions properly encoded
- ☐ Madrega — d_oraita / d_rabanan / minhag levels correct
- ☐ Machloket — both/all positions accurately represented, not collapsed
- ☐ Makor chain — source citations accurate and complete (verify against Sefaria)
- ☐ Context — lechatchila vs bedi'avad distinctions where relevant
- ☐ Practical alignment — encoded rules match commonly-accepted psak

### Technical accuracy

- ☐ Predicates from the registry (no ad-hoc names)
- ☐ Variables scoped properly (no unsafe vars)
- ☐ Negation-as-failure only for legitimate exceptions
- ☐ World inheritance leveraged correctly
- ☐ Override mechanism used for disagreements
- ☐ New vocabulary directives present (`@declare` / `@sort` / `@enum`)
- ☐ `@encoding_note` on every non-obvious rule
- ☐ Build produces zero warnings

### Per-decision sign-off

For EACH decision in `encoding-decisions.yaml`:

- ☐ Decision shown with its alternatives + confidence + practical impact
- ☐ HLL rules that implement it listed (by `@rule(id)`)
- ☐ Your verdict captured in the YAML as `reviewed: true` with a timestamp
- ☐ Every "debatable" decision has an explicit follow-up note

### Artifacts + dashboard

- ☐ `review-package-YD-{siman}-{seif}.md` present
- ☐ Every decision in `encoding-decisions.yaml` has `reviewed: true`
- ☐ ≥5 notes; checkpoint metadata has `checklistProgress == "complete"`
- ☐ `validation-report-review.md` with `passed: true`

---

## 7. Phase 5 — commit (archive + git + Copilot loop)

### Pre-commit gates (hook-checked; should all be green)

- ☐ All four prior checkpoints show `approved` in the dashboard
- ☐ `ruff check .` exits 0
- ☐ `ruff format --check .` exits 0
- ☐ `mypy --config-file pyproject.toml` exits 0
- ☐ `cd dashboard/backend && PYTHONPATH=. pytest tests/ -q` exits 0 (backend suite)
- ☐ `cd marketplace/plugins/mistaber-skills && pytest tests/ -q` exits 0 (plugin suite)
- ☐ `pytest tests/ -q` exits 0 (engine / repo-root suite)

### Archive layout — the "session truly complete" invariant

> A session is truly complete **only** when ALL THREE of the following items
> have been committed together in the same commit. Any one missing and the
> encoding is considered incomplete — regardless of test pass, PR merge, or
> dashboard state. Verify each explicitly before approving the commit phase.

- ☐ **dsl/corpus source preserved** — `mistaber/dsl/corpus/yd_{N}/seif_{M}.hll` (or siman-scoped equivalent) is staged and committed. This is the regenerable source of truth; the `.mistaber-artifacts/` copy alone does NOT count.
- ☐ **corpus archive preserved** — `mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/` contains the full artifact set (corpus-report, sources, chain, encoding-decisions, encoding-report, validation-report, review-package, tests/).
- ☐ **corpus-manifest.yaml updated** — `mistaber/corpus/corpus-manifest.yaml` has a row for `{N}:{M}` carrying status, commit hash, archive path, reviewer, completion date, and rule/world counts, and that row is in the same commit as the DSL + archive files above.

Generated outputs should also be present: `ontology/corpus/yd_{N}/seif_{M}.lp` (regenerated via `python -m mistaber.dsl.build`), plus any updates to `base.yaml` / `meta.lp` the build emitted.

### Commit message

- ☐ Follows the convention `feat(ontology): encode YD {siman}:{seif} - {topic}`
- ☐ Lists rule count, worlds, test count
- ☐ Lists decisions by confidence (`{definitive}/{probable}/{debatable}`)
- ☐ Has `Reviewed-by: {your name}` line
- ☐ Has `Co-authored-by: Mistaber Code <code@mistaber.ai>` attribution

### Post-commit Copilot loop

- ☐ Agent runs `/mistaber-review-copilot {PR_NUMBER}` after PR creation
- ☐ Up to 10 iterations processing `copilot[bot]` and `github-advanced-security[bot]` comments
- ☐ Each comment triaged with `AskUserQuestion` — you choose Fix / Reply / Skip
- ☐ Each chosen Fix re-runs the validator at commit scope before pushing

### Final validation + dashboard

- ☐ `validation-report-commit.md` with `passed: true`
- ☐ Checkpoint metadata has `commit_hash` and `files_committed`
- ☐ ≥4 notes for this phase

---

## 8. Final sanity pass (before closing the session)

- ☐ Session in dashboard shows `phase == commit` + `status == complete`
- ☐ All five `validation-report-*.md` files present with `passed: true`
- ☐ PR merged into main; `session/{user}/{seif}` branch deleted locally **and** on origin
- ☐ Corpus archive visible in the dashboard's Corpus Coverage view
- ☐ Opening the seif in the Ontology Browser shows the new worlds/rules you just approved
- ☐ **Re-verify the three-part completion invariant** (§7 Archive layout): `dsl/corpus/yd_{N}/seif_{M}.hll` present, `corpus/yoreh_deah/siman_{N}/seif_{M}/` populated, and `corpus/corpus-manifest.yaml` row for this seif all landed in the same commit. Without all three, the session is NOT truly complete regardless of what else succeeded.
