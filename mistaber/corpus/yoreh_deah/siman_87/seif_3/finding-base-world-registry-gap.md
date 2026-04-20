# Finding: Base World Registry Gap

**Reference:** YD 87:3 validation, Phase 3 rev 2
**Found during:** User review of validate checkpoint
**Severity:** Low (pre-existing, no runtime impact)
**Type:** Registry/dashboard consistency

## 1. Observation

The `base` world exists at runtime (`world(base).` fact) but is absent from `base.yaml` world registry:

```
Runtime worlds (ASP):     9 — base, mechaber, rema, gra, ashk_ah, ashk_mb, sefardi_yo, bach, minhag_ashk_fish_dairy
Registry worlds (YAML):   8 — same minus base
```

## 2. Root Cause

### Grammar constraint
The HLL grammar (grammar.lark line 25) requires a parent argument for `@world_def`:

```lark
world_def_directive: "@world_def" "(" IDENTIFIER "," parent_spec ("," kv_pair)* ")"
parent_spec: IDENTIFIER | "[" id_list "]"
```

**Parent is MANDATORY.** `@world_def(base)` or `@world_def(base, [])` would fail at parse time — the comma + parent_spec are not optional.

### Parser enforcement
`parser.py` (lines 404-414) expects `items[1]` to contain parent list. No fallback for missing parent.

### Intentional convention
`worlds/base.hll` uses raw ASP `world(base).` because:
- `base` is the root of the Kripke hierarchy — it inherits from nothing
- `@world_def` is designed for child worlds with parent accessibility
- The pattern is consistent: infrastructure (root world + kripke_rules) uses raw ASP; authored worlds use directives

All 8 other worlds use `@world_def(X, parent)` with an explicit parent reference back to `base` or another world.

### CLAUDE.md documentation
- "base — Shared facts everyone agrees on" (Kripke Worlds section)
- No explicit guidance on whether `base` should use `@world_def`
- No prohibition of raw `world(X).` facts

## 3. Impact Analysis

| Consumer | Impact |
|---|---|
| MistaberEngine (runtime) | None — `world(base).` fact works identically to `@world_def`-generated output |
| `base.yaml` world registry | **Gap** — `base` absent; tools reading registry miss root |
| Dashboard ontology graph | Root node absent from Kripke visualization |
| `meta.lp` predicates | Partial — `world(base)` IS emitted as ASP fact; predicate meta for `base` world is NOT in meta.lp world section |
| Existing tests | None — 730 tests pass; `engine.query('world(W)')` returns 9 worlds including base |
| Encoding correctness | None — Kripke accessibility (`accessible(mechaber, base)`, etc.) works via raw facts |

## 4. Options Evaluated

### Option A: Leave as-is (status quo)
- **Pro:** Pre-existing, no runtime impact, not a regression from YD 87:3 work
- **Pro:** Architecturally intentional (root worlds are bootstraps, not authored entities)
- **Con:** Registry inconsistency persists; new encoders may be confused
- **Verdict:** Safe but incomplete

### Option B: Extend grammar for rootless @world_def
- Would require: grammar change (`parent_spec` → optional), parser change, test additions
- **Pro:** Clean — every world goes through the same pipeline
- **Pro:** `base` would appear in `base.yaml` registry and dashboard
- **Con:** Non-trivial parser change; requires careful handling in YAMLMerger (parent=[] case)
- **Con:** Out of scope for YD 87:3 encoding session
- **Verdict:** Correct long-term fix, wrong time to make it

### Option C: Add @world_root directive
- New directive `@world_root(base)` — dedicated syntax for rootless worlds
- **Pro:** Clean separation of root vs child semantics
- **Pro:** No backward-compat concern (new directive, existing files unchanged)
- **Con:** Still requires grammar/parser change
- **Con:** Adds a directive for a single use case (only `base` is rootless)
- **Verdict:** Over-engineered for one world

### Option D: Hardcode base into build pipeline
- `YAMLMerger` would auto-inject `{name: base, parents: [], era: null}` into registry if not found
- **Pro:** Zero HLL changes, zero grammar changes
- **Pro:** `base.yaml` becomes complete
- **Con:** Special case in code, not in source
- **Con:** Somewhat hacky
- **Verdict:** Pragmatic short-term fix

### Option E: Separate issue/ticket + document finding
- Open issue tracking the gap, document in this artifact
- Add `base` to registry manually in `base.yaml` as a one-time fix (yaml is auto-generated from @declare/@world_def, but could have a "pinned" section)
- **Pro:** Acknowledges the issue without scope-creeping this encoding session
- **Pro:** Clear trail for future fix
- **Con:** Doesn't solve anything yet
- **Verdict:** Responsible

## 5. Recommendation

**Option E (document + issue) now, with Option B as the tracked fix.**

Reasoning:
1. This is **pre-existing technical debt**, not a YD 87:3 regression
2. Fixing the grammar/parser is real work that should go through its own review cycle
3. Within this encoding session, documenting the finding is responsible without scope-creep
4. The runtime is unaffected — the gap is dashboard-only

Proposed text for issue:
> "The HLL grammar requires @world_def to have a parent argument, making it impossible to declare the root `base` world via directive. As a result, `base` is absent from the base.yaml world registry. Proposal: extend grammar to support `@world_def(base)` (parentless) or `@world_def(base, root)` with reserved keyword."

## 6. Existing Pattern Documentation

For reference, the current pattern across all world files:

| File | Declaration | Parent | In base.yaml? |
|---|---|---|---|
| `worlds/base.hll` | `world(base).` (raw ASP) | none (root) | **NO** |
| `worlds/mechaber.hll` | `@world_def(mechaber, base)` | base | Yes |
| `worlds/rema.hll` | `@world_def(rema, base)` | base | Yes |
| `worlds/gra.hll` | `@world_def(gra, base)` | base | Yes |
| `worlds/ashk_ah.hll` | `@world_def(ashk_ah, [rema, gra])` | rema, gra | Yes |
| `worlds/ashk_mb.hll` | `@world_def(ashk_mb, rema)` | rema | Yes |
| `worlds/sefardi_yo.hll` | `@world_def(sefardi_yo, mechaber)` | mechaber | Yes |
| `worlds/bach.hll` | `@world_def(bach, mechaber)` | mechaber | Yes |
| `worlds/minhag_ashk_fish_dairy.hll` | `@world_def(minhag_ashk_fish_dairy, mechaber)` | mechaber | Yes |
