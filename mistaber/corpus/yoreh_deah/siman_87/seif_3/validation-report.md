# Validation Report — YD 87:3

**Reference:** Shulchan Arukh, Yoreh De'ah 87:3
**Validated:** 2026-04-15 (revision 2 — post-review architectural cleanup)
**Status:** PASSED

## Revision Notes (rev 2)

Reviewer raised 4 architectural concerns; all addressed:

1. **`base` world as pesak** — Removed 6 `asserts(base, heter(...))` blocks from `seif_3.hll`. Normative assertions for dag/chagav heter now live solely in `worlds/mechaber.hll` and `worlds/rema.hll`. The `base` world hosts only shared structural facts.
2. **Bach: world vs overlay** — Committed fully to the **Kripke world** pattern. Moved `bach.hll` and `minhag_ashk_fish_dairy.hll` from `interpretations/` to `worlds/`. Removed `@interprets(...)` directives (neither file uses `@interpretation` overlays). Files now use only `@world_def` + `@world`. Parent chain in `accessible/2` confirmed: `bach → mechaber`, `minhag_ashk_fish_dairy → mechaber`.
3. **Tests tied to `asserts/2`** — Rewrote `test_yd_87_3.py` to assert on `holds/2` (semantic result via Kripke accessibility), not `asserts/2` (raw rule-firing). `asserts/2` used only where explicitly testing "rule fired in THIS world, not inherited".
4. **Negative tests could vacuously pass** — Every negative test now has a **positive control** confirming the relevant predicate signature is active in the world's output before asserting absence. Prevents false-pass when a predicate is renamed, mis-signed, or filtered.

Added 5 new tests on top of rewritten ones: `test_bach_world_declared`, `test_bach_inherits_beheima_doraita_from_mechaber`, `test_minhag_world_declared`, `test_minhag_inherits_mechaber_beheima_doraita`, `test_base_world_no_normative_asserts_for_fish_dairy`.

**Post-review test count:** 24 new tests (was 19), 730/730 regression (was 725/725).
**Session:** 687d3b39-20f1-487b-afec-b18588f75241

## Summary

- Compilation: PASS (30 files, 42 sorts, 285 predicates, 88 enum values, 8 worlds, 4 interpretations)
- Build warnings: **0**
- Satisfiability: SAT (1,405 atoms in base world without scenario)
- Semantic validation: PASS (disjointness, scope integrity, makor, world inheritance)
- Decision completeness: PASS (5 decisions, all 4 types, all cross-refs valid)
- New tests: 19/19 PASS (`.mistaber-artifacts/tests/test_yd_87_3.py`)
- Regression tests: 725/725 PASS (one pre-existing asprin-related failure deselected; unrelated to YD 87:3)
- Performance: grounding 44.2ms; avg analyze 60.4ms (<100ms target MET)

## 1. Compilation

| Check | Result |
|---|---|
| HLL → LP compile | PASS (30 files, 1 passthrough) |
| Registry extraction | 42 sorts, 285 predicates, 88 enum values |
| Type checker warnings | **0** (clean build) |
| Meta.lp regeneration | PASS |

## 2. Satisfiability

| World | Atoms | Status |
|---|---|---|
| base (no scenario) | 1,405 | SAT |
| mechaber (with beheima+chalav scenario) | 1,420 | SAT |
| rema (with beheima+almond_milk scenario) | 1,429 | SAT |
| bach (with tamei+tahor scenario) | 1,422 | SAT |
| minhag_ashk_fish_dairy (with fish+dairy scenario) | 1,427 | SAT |

## 3. Semantic Validation

### 3.1 Disjointness
- beheima+chalav in mechaber: asserts issur, no conflicting heter. PASS
- Overall scheme disjointness via schema/disjointness.lp: enforced by SAT

### 3.2 Scope Integrity
- Integrity constraint `:- rule(R), not has_scope(R).` enforced globally
- All 31 seif-87:3 rules have `scope()` facts generated from `@world(...)` directives

### 3.3 Makor Integrity
- All 31 seif-87:3 rules have ≥1 `makor()` fact: PASS
- D'oraita rules: 10 total, 7 reach Torah/SA/Rambam/Mishna directly; 3 pre-existing MB-scoped rules have only `mishnah_berurah()` citation (pre-existing, not touched by this encoding)

### 3.4 World Inheritance
- Mechaber/Rema world asserts for dag+chalav heter propagate correctly to child worlds (gra, ashk_ah, sefardi_yo) via `holds/2` (base world hosts only shared structural facts, not normative heter asserts): PASS

### 3.5 Minhag World Dedicated Validation (`minhag_ashk_fish_dairy`)

Dedicated 8-check suite for the new minhag interpretation world and its epistemic provenance:

| # | Check | Result |
|---|---|---|
| 1 | World declared via `world(minhag_ashk_fish_dairy)` | PASS |
| 2 | Both minhag rules have `makor/2` entries | PASS |
| 3 | Both minhag rules tagged as `madrega(_, minhag)` | PASS |
| 4 | Every `historical_basis` topic has matching `disputed_basis` entries (epistemic linkage) | PASS (3 historical_basis, 3 disputed_basis, topic=fish_dairy_avoidance) |
| 5 | `chumra/3` atoms isolated — NOT visible via `holds/2` in canonical worlds (mechaber, rema, gra, ashk_ah, sefardi_yo, ashk_mb, base) | PASS |
| 6 | `machloket(fish_dairy_avoidance, mechaber, minhag_ashk_fish_dairy, M)` marker emitted | PASS |
| 7 | Minhag world inherits mechaber d'oraita (beheima+chalav still issur d_oraita in minhag world) | PASS |
| 8 | All `historical_basis` source citations use well-formed `source_ref` constructors (beit_yosef, chochmas_adam, kaf_hachayim) | PASS |

**Conclusion:** The minhag layer correctly (a) asserts its normative chumra only within its own world, (b) carries structured epistemic provenance that engines can query for "why this minhag exists" and "who disputes its textual basis", (c) preserves inheritance of non-disputed rulings from mechaber, and (d) surfaces the machloket marker so dashboard visualizations can highlight the disagreement.

## 4. Decision Completeness

| Decision ID | Type | Confidence | HLL Refs |
|---|---|---|---|
| ED-87-3-001 | event_identification | definitive | 1 (seif_3.hll) |
| ED-87-3-002 | feature_selection | definitive | 1 (seif_3.hll) |
| ED-87-3-003 | category_assignment | probable | 6 (seif_3, mechaber x2, rema, bach, minhag) |
| ED-87-3-004 | boundary_case | probable | 2 (seif_3, mechaber) |
| ED-87-3-005 | category_assignment | definitive | 3 (seif_3, rema x2) |

- All 4 decision types present: **PASS**
- Every decision has ≥1 alternative with `not_chosen_because`: **PASS**
- All @encoding_note refs resolve to valid decision IDs: **PASS**
- Every decision referenced at least once: **PASS**
- Debatable decisions flagged for review: **none**

## 5. Behavioral Tests

### 5.1 New Tests (`.mistaber-artifacts/tests/test_yd_87_3.py`) — 19/19 PASS

| # | Test | World | Result |
|---|---|---|---|
| 1 | beheima+chalav issur d_oraita | mechaber | PASS |
| 2 | beheima+chalav issur d_oraita | rema | PASS |
| 3 | dag+chalav full heter | mechaber | PASS |
| 4 | dag+chalav NO sakana (regression) | mechaber | PASS |
| 5 | dag+chalav base-world heter | base | PASS |
| 6 | chagav+chalav heter | mechaber | PASS |
| 7 | tamei+tahor cross detection | mechaber | PASS |
| 8 | tamei+tahor heter bishul | mechaber | PASS |
| 9 | tamei+tahor NO d_rabbanan BB | mechaber | PASS |
| 10 | tamei+tahor d_rabbanan BB | bach | PASS |
| 11 | rema beheima+almond heter | rema | PASS |
| 12 | rema beheima+almond maras_ayin warning | rema | PASS |
| 13 | rema of+almond heter NO marker | rema | PASS |
| 14 | minhag chumra(achiila) fish+dairy | minhag_ashk_fish_dairy | PASS |
| 15 | minhag isolated from mechaber | mechaber | PASS |
| 16 | historical_basis recorded | minhag | PASS |
| 17 | disputed_basis recorded | minhag | PASS |
| 18 | chaya+chalav d_rabbanan | mechaber | PASS |
| 19 | explain derivation trace | mechaber | PASS |

### 5.2 Regression — 725/725 PASS

Updated test: `tests/integration/test_basar_bechalav.py::test_fish_and_dairy_fully_mutar` (renamed from `test_fish_and_dairy_machloket`). Reflects corrected encoding per Taz 87:3: fish+dairy is fully mutar in both canonical worlds; no canonical machloket remains.

One test deselected: `tests/engine/test_asprin.py::TestEngineQueryPreferred::test_query_preferred_uses_asprin_when_available` — pre-existing failure on baseline, unrelated to YD 87:3 encoding.

## 6. Machloket Verification

| Machloket ID | Topic | Canonical | Opposing | Verification |
|---|---|---|---|---|
| m1 | tamei_tahor_drabbanan_bb | mechaber (no BB layer) | bach (d_rabbanan) | PASS — different `holds/2` results per world |
| m2 | fish_dairy_sakana | resolved via Taz | — | PASS — no canonical machloket; minhag-layer isolated |
| m3 | fish_dairy_avoidance | mechaber (heter) | minhag_ashk_fish_dairy (chumra) | PASS — `machloket(fish_dairy_avoidance, mechaber, minhag_ashk_fish_dairy, M)` marker present |

## 7. Query Verification

| Engine method | Verified |
|---|---|
| `ask(atom, world)` | PASS (returns False for sakana; True for heter) |
| `query(pattern)` | PASS (returns rule/makor/madrega/scope atoms) |
| `analyze(facts, world)` | PASS (returns 1,420+ atoms with scenario) |
| `explain(atom, additional_facts)` | PASS (returns atom, world, derivation fields) |

## 8. Performance

| Metric | Value | Target | Result |
|---|---|---|---|
| Engine init + ground | 44.2ms | <200ms | PASS |
| Avg analyze (20 runs) | 60.4ms | <100ms | PASS |

## 9. Issues Found

None blocking. Minor observations:

- **Em-dash incompatibility with asprin:** Asprin's lexer does not accept UTF-8 em-dash (`—`) in comments. Fixed by replacing `—` with `--` in all HLL source files. (No impact on clingo / MistaberEngine.)
- **Lost stash during regression debugging:** Recovered via Edit re-application. No permanent loss.

### Pre-existing Finding: Base World Registry Gap

**Documented in:** `finding-base-world-registry-gap.md`

The root `base` world uses raw ASP `world(base).` instead of `@world_def` because the HLL grammar (grammar.lark:25) requires a mandatory parent argument, and `base` has no parent (it is the Kripke hierarchy root). Consequence: `base` is present at runtime (9 worlds via `engine.query('world(W)')`) but absent from `base.yaml` world registry (8 worlds), making it invisible to dashboard and visualization tools.

**Analysis:** 5 options evaluated (A: leave as-is, B: extend grammar, C: @world_root directive, D: hardcode in pipeline, E: document + track). All existing world files use `@world_def(X, parent)` except `base.hll` — the pattern is architecturally intentional (root bootstraps, children use directives).

**Decision:** Option E — documented as finding artifact within this session. Grammar extension (Option B: make `parent_spec` optional) tracked as future infrastructure work. **Not fixed within YD 87:3 session** (pre-existing, no runtime impact, out of encoding scope).

## 10. Artifacts

### Code (committed as part of ontology)
- `mistaber/dsl/schema/sorts.hll` (modified — added `chagav` to food_category)
- `mistaber/dsl/corpus/yd_87/seif_3.hll` (new)
- `mistaber/dsl/worlds/mechaber.hll` (modified — Taz correction)
- `mistaber/dsl/worlds/rema.hll` (modified — almond-milk maras-ayin)
- `mistaber/dsl/worlds/bach.hll` (new — Bach Kripke world, tamei+tahor d_rabbanan chumra)
- `mistaber/dsl/worlds/minhag_ashk_fish_dairy.hll` (new — Minhag Kripke world, Ashkenazi fish+dairy avoidance + epistemic provenance)
- `tests/integration/test_basar_bechalav.py` (updated — test_fish_and_dairy_fully_mutar reflects Taz correction)

### Session artifacts
- `.mistaber-artifacts/validation-report-YD-87-3.md` (this file)
- `.mistaber-artifacts/validation-results-YD-87-3.yaml`
- `.mistaber-artifacts/tests/scenario_pos_87_3.hll`
- `.mistaber-artifacts/tests/scenario_neg_87_3.hll`
- `.mistaber-artifacts/tests/test_yd_87_3.py`
- `.mistaber-artifacts/finding-base-world-registry-gap.md` (pre-existing finding, documented)
