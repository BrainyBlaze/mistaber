# Human Reviewer Checklist — Mistaber Encoding Agent

**Audience:** the halachic expert (rav/talmid chacham) who supervises an encoding session.
**Purpose:** catch when the agent forgets or bypasses a required step, so you can stop it and ask it to fix.

You do **not** need to read agent code. Everything here is observable via the dashboard, the session's `.mistaber-artifacts/` directory, and the GraphQL/terminal outputs the agent surfaces. If any ☐ stays unchecked when the agent asks to advance a phase, that is a red flag — ask the agent to address it before approving.

---

## Cross-cutting red flags (interrupt immediately)

- ☐ Agent edits files under `mistaber/ontology/` directly (it must edit only `dsl/` and run the build)
- ☐ Agent writes raw `.lp` scenarios (scenarios must be `.hll` and compile cleanly)
- ☐ Agent imports `clingo` directly or calls `subprocess clingo ...` (must use `mistaber` CLI / `MistaberEngine`)
- ☐ Agent fetches Sefaria text via `WebFetch` or HTTP (must use Sefaria MCP tools — `ToolSearch query: "sefaria"` first)
- ☐ Agent writes questions into a YAML file instead of asking via `AskUserQuestion` interactively
- ☐ Agent advances a phase without the `encoding-validator` subagent first reporting `passed: true`
- ☐ Agent proposes to commit without **every** prior checkpoint showing `approved` in the dashboard
- ☐ Agent skips `ruff + ruff format --check + mypy + pytest` before requesting commit approval

---

## Phase 1 — corpus-prep (source gathering + encoding decisions)

Agent deliverables you should see:

- ☐ `corpus-report-YD-{siman}-{seif}.md` — fetched primary text + commentaries
- ☐ `corpus-sources-YD-{siman}-{seif}.yaml` — structured source list with Sefaria refs
- ☐ `corpus-chain-YD-{siman}-{seif}.mermaid` — visual source-chain diagram
- ☐ `encoding-decisions-YD-{siman}-{seif}.yaml` — at least one decision **for each of four types**: `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`

Dashboard signals:

- ☐ Phase checkpoint goes `not_started` → `in_progress` → `pending_review` → `approved` in order
- ☐ Every Sefaria fetch appears as a row in the source chain (`log_source_fetch`)
- ☐ At least five phase notes (`add_note`) including one per encoding decision
- ☐ `complexity_score` + `dependencies` populated

Rabbinic content you verify:

- ☐ Primary text is the correct Shulchan Aruch Yoreh Deah siman/seif
- ☐ Commentaries cited match the siman (Shach, Taz, Beit Yosef, Darkei Moshe, Gra, Aruch HaShulchan, Yalkut Yosef as relevant)
- ☐ Every @encoding_note rationale references Talmudic sugya or posek correctly
- ☐ Each decision's `alternatives` includes at least one other plausible reading with clear `not_chosen_because`
- ☐ Decisions tagged `confidence: definitive/probable/debatable` match the actual rabbinic consensus

Before approving: agent invokes `encoding-validator` → `validation-report-corpus-prep.md` shows `passed: true`.

---

## Phase 2 — hll-encode (formal rules)

Agent deliverables:

- ☐ New `.hll` file(s) under `mistaber/dsl/corpus/yd_{siman}/` (never under `ontology/`)
- ☐ `encoding-report-YD-{siman}-{seif}.md` summarising rule count, predicates touched, worlds affected
- ☐ `python -m mistaber.dsl.build` ran successfully — `base.yaml` + `ontology/corpus/yd_{siman}/*.lp` regenerated

Content invariants the agent MUST satisfy:

- ☐ Every new predicate has `@declare(name, [arg_sorts], hebrew="…", english="…")`
- ☐ Every new sort has `@sort`, every new enumeration has `@enum`
- ☐ Every rule block has `@rule(id)`, `@makor([...])`, `@madrega(level)`
- ☐ Each `@encoding_note` cross-references a decision ID (`ED-{siman}-{seif}-{NNN}`) from Phase 1
- ☐ Every machloket side is encoded (e.g. both `asserts(mechaber, ...)` and `asserts(rema, ...)` where applicable)
- ☐ Rule IDs follow the convention and do not collide with existing IDs

Dashboard: phase notes ≥5; `metadata.rulesCount` + `metadata.worlds` populated.

Before approving: validator report for `hll-encode` shows `passed: true`.

---

## Phase 3 — validate (executable verification)

Agent deliverables:

- ☐ `.mistaber-artifacts/tests/scenario_pos_{siman}_{seif}.hll` — positive scenario that should fire the encoded rules
- ☐ `.mistaber-artifacts/tests/scenario_neg_{siman}_{seif}.hll` — negative scenario that should NOT fire them
- ☐ `.mistaber-artifacts/tests/test_yd_{siman}_{seif}.py` — pytest reproducing the scenarios through `MistaberEngine.analyze()`
- ☐ `validation-report-YD-{siman}-{seif}.md`

### `@show` directives in scenario files (mandatory — without them the trace is unverifiable)

Each scenario `.hll` must declare what the engine should project, otherwise the output is ~1000 atoms of ontology noise. Open each scenario file and confirm:

- ☐ `@show(holds/2)` — the final-answer predicate; every rabbinic claim is read from here
- ☐ `@show(asserts/2)` — who originally stated the claim (rules out inherited-only rulings)
- ☐ `@show(holds_via/3)` — how the claim reached each world (`asserted` / `endorsed` / `inherited(parent)`)
- ☐ `@show` directives for EACH new helper predicate the encoding introduced (e.g. `@show(is_beheima_chalav_mixture/1)`) — so you can see the classification step, not just the conclusion
- ☐ For machloket scenarios: `@show(overridden/2)` and `@show(override/3)` so the override edge is explicit
- ☐ For disputed rulings on sakana / heter / issur: `@show(sakana/1)`, `@show(heter/2)`, plus the specific issur form in the source (`issur/4` or the pattern used in the encoding)
- ☐ No `@show(food/1)` / `@show(mixture/1)` / `@show(contains/2)` — those are scenario inputs, not inference; including them only adds noise

### Runs you should see in the agent's transcript

- ☐ `mistaber --ontology ./mistaber/ontology analyze <scenario.hll> --world <w>` — run **per relevant world** (at minimum: mechaber, rema; plus any parent/child world whose behaviour the encoding changes)
- ☐ `mistaber --ontology ./mistaber/ontology machloket "<pattern>"` — for every disputed topic, to confirm the engine itself sees the dispute
- ☐ `mistaber --ontology ./mistaber/ontology explain "<target_atom>" --world <w> --facts "<scenario_facts>"` — xclingo derivation tree, **one per key claim** (see next section)
- ☐ `pytest .mistaber-artifacts/tests/` — all new tests pass

### xclingo traces — what each trace MUST contain

Run `explain` for every principal `holds(...)` the encoding introduces. The returned tree must show the full chain, not an empty/"No derivation trace available" stub. For each:

- ☐ Tree depth ≥3 (conclusion → `holds_via(…)` → `asserts(W, …)` or `endorses(W, …)` → rule body → scenario facts)
- ☐ The rule that fires is identifiable by its `@rule(id)` — cross-check that the ID matches Phase-2 encoding
- ☐ `@makor` sources from Phase 2 visible on the rule node — trace back to a Shulchan Aruch siman:seif, Talmud, Torah, or commentary
- ☐ For inherited claims: the tree contains `holds_via(inherited(<parent_world>), …)` with `accessible(<child>, <parent>)` as a branch — the Kripke edge is explicit, not hidden
- ☐ For endorsed claims: `holds_via(endorsed, …)` appears separately from `asserted` — the trace distinguishes "derived the same conclusion independently" from "inherited by accessibility"
- ☐ For override cases: `explain` on the overridden atom in the overriding world should return **no derivation** (correct — the atom shouldn't hold there); run `explain` on the `overridden(Prop, W)` atom instead to see the override rule firing

### Rabbinic content you verify from the scenario outputs

- ☐ Atoms at `d_oraita` appear only where the halachah is biblical
- ☐ Atoms at `d_rabanan` appear only where the halachah is rabbinic
- ☐ `sakana` atoms appear only where the source cites danger (not issur proper)
- ☐ Machloket scenarios show disjoint `holds(...)` surfaces in the two worlds
- ☐ Kripke inheritance (`holds_via(inherited(parent), ...)`) fires only where the child world did not explicitly override
- ☐ `holding_strength(strong, ...)` appears for directly-asserted positions; `moderate` for inherited-from-direct-parent — any encoding that claims a "strong" ruling in a world that only inherits is a bug

Dashboard: phase notes ≥4; `test_results` + `compile_results` in checkpoint metadata. Validator report for `validate` shows `passed: true`.

---

## Phase 4 — review (interactive halachic + technical sign-off)

Each item below MUST be presented by the agent via `AskUserQuestion` — not dumped as text for you to nod at.

**Halachic accuracy — agent must ask, you answer per item:**

- ☐ Ruling accuracy — encoding reflects the SA's actual ruling
- ☐ Conditions — all conditions from the source are captured
- ☐ Exceptions — all exceptions properly encoded
- ☐ Madrega correct — d_oraita / d_rabanan / minhag levels match the source
- ☐ Machloket — both/all positions accurately represented, not collapsed
- ☐ Makor chain — source citations accurate and complete (verify against Sefaria links)
- ☐ Context — lechatchila vs bedi'avad distinctions where relevant
- ☐ Practical alignment — encoded rules match widely-accepted psak

**Technical accuracy — agent must ask:**

- ☐ Predicates used per registry (no ad-hoc names)
- ☐ Variables scoped properly (no unsafe vars)
- ☐ Negation-as-failure used only for legitimate exceptions
- ☐ World inheritance leveraged correctly
- ☐ Override mechanism used for disagreements
- ☐ New vocabulary directives present (`@declare` / `@sort` / `@enum`)
- ☐ `@encoding_note` explains every non-obvious rule
- ☐ Build produces zero warnings

**Encoding-decision sign-off — agent must ask for each decision individually:**

- ☐ Every decision from Phase 1 was presented for review (count matches `encoding-decisions.yaml`)
- ☐ Each decision's alternatives were shown to you, not hidden
- ☐ `confidence` level re-verified against your judgement
- ☐ Any "debatable" decision has an explicit plan or note for future revisiting

Dashboard: phase notes ≥5; `metadata.checklistProgress == complete`. Validator report for `review` shows `passed: true`.

---

## Phase 5 — commit (archive + git + Copilot loop)

Before commit runs:

- ☐ All four prior checkpoints show `approved` in the dashboard
- ☐ `ruff check . && ruff format --check . && mypy && pytest` all pass, logged in the transcript
- ☐ Generated ontology artifacts committed alongside DSL sources (so `ontology/` matches `dsl/`)

Archive layout after commit:

- ☐ `mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/` contains the full artifact set (corpus-report, sources, chain, encoding-decisions, encoding-report, validation-report, review-package, tests/)
- ☐ `mistaber/corpus/corpus-manifest.yaml` updated with this seif's entry
- ☐ Git commit message follows the `feat(ontology): encode YD {siman}:{seif} - {topic}` convention and lists decision counts + reviewer

Post-commit Copilot review loop:

- ☐ Agent launches `/mistaber-review-copilot {PR_NUMBER}` after PR creation
- ☐ Up to 10 iterations processing Copilot/CodeQL comments with **your** triage (agent must ask before each fix)
- ☐ Each chosen fix re-runs the validator at commit scope before being pushed

Validator report for `commit` shows `passed: true` with `commit_hash` + `files_committed` in metadata.

---

## Final sanity pass (before closing the session)

- ☐ Session visible in the dashboard with `phase == commit` and `status == complete`
- ☐ All five `validation-report-*.md` files present and all show `passed: true`
- ☐ PR merged; `session/{user}/{seif}` branch deleted locally and on origin
- ☐ Corpus archive viewable in the dashboard "Corpus Coverage" view
- ☐ You can open the newly-encoded seif in the Ontology Browser and see the new worlds/rules
