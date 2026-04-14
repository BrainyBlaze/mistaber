# Validation Report — Shulchan Arukh, Yoreh De'ah 87:2

**Reference:** YD 87:2 (scope expansion of "kid" and "mother's milk")
**Session:** 687d3b39-20f1-487b-afec-b18588f75241
**Validated:** 2026-04-14
**Status:** ✅ **PASSED**

## 1. Summary

| Check family                  | Result     |
|-------------------------------|------------|
| Compilation                   | ✅ passed  |
| Semantic validation           | ✅ passed  |
| Decision completeness         | ✅ passed  |
| Behavioral (scenarios + pytest)| ✅ 15/15   |
| Regression                    | ✅ 706/707 (1 unrelated pre-existing fail)  |

## 2. Compilation

| Check                | Result |
|----------------------|--------|
| `python -m mistaber.dsl.build` | ✅ pass (28 .hll files, 269 predicates, 6 worlds, 2 interpretations) |
| Type-checker warnings | 0 |
| Type-checker errors | 0 |
| ASP grounding via `MistaberEngine` | ✅ pass |
| Satisfiability | ✅ SAT |

## 3. Semantic Validation

| Check                                      | Result |
|--------------------------------------------|--------|
| Disjointness constraints                   | ✅ pass |
| World inheritance                          | ✅ pass |
| Vocabulary completeness (all new preds declared) | ✅ pass |
| `base.yaml` updated with 7 new predicates | ✅ pass |
| `@encoding_note` present (5 in file)       | ✅ pass |
| Madrega consistency                        | n/a (no `@rule`/`@madrega` blocks — definitional file per ED-87-2-003) |
| Makor integrity                            | n/a (no `asserts()` rules — 87:2 is meta-scope, not a new normative atom) |

## 4. Decision Completeness

| Decision ID   | Type                  | Confidence | Cross-referenced in HLL? |
|---------------|-----------------------|------------|--------------------------|
| ED-87-2-001   | event_identification  | definitive | ✅ 2 `@encoding_note` refs |
| ED-87-2-002   | feature_selection     | definitive | ✅ 2 `@encoding_note` refs |
| ED-87-2-003   | category_assignment   | definitive | ✅ 1 `@encoding_note` ref  |
| ED-87-2-004   | boundary_case         | definitive | ✅ 2 `@encoding_note` refs |

- 4/4 decision types present
- 4 decisions, all with required fields (`confidence`, `practical_impact`, ≥1 `alternative`)
- 5 `@encoding_note` directives in `seif_2.hll`, all reference valid IDs
- Each decision has ≥1 HLL reference
- No debatable decisions to flag

## 5. Behavioral Tests

### Engine-level scenarios (integration with `yd_87/base.hll`)

All scenarios use **category-level facts only** (`food_type(X, beheima|chaya|of|dag|chalav)`) — no species tags, no mother-relation — because that is exactly the widened scope 87:2 sanctions.

| Scenario | Expectation | Result |
|----------|-------------|--------|
| `food_type(X, beheima)` + `food_type(Y, chalav)` in mechaber | `is_beheima_chalav_mixture(m1)`, 3× `asserts(mechaber, issur(..., d_oraita))` (achiila/bishul/hanaah) | ✅ pass |
| **s2 parity**: 'mother's milk' pairing vs 'other milk' pairing | Both derive `is_beheima_chalav_mixture` + d_oraita issur identically (mother-relation irrelevant per 87:2) | ✅ pass |
| `food_type(X, chaya)` + chalav | NOT `is_beheima_chalav_mixture(m2)`; IS `is_chaya_chalav_mixture(m2)`; NO `d_oraita` madrega | ✅ pass |
| `food_type(X, of)` + chalav | NOT `is_beheima_chalav_mixture(m3)`; IS `is_of_chalav_mixture(m3)`; NO `d_oraita` madrega | ✅ pass |
| `food_type(X, dag)` + chalav | NOT `is_beheima_chalav_mixture(m4)`; IS `is_dag_chalav_mixture(m4)`; NO `d_oraita` madrega | ✅ pass |

### Scope-expansion queries (87:2-specific)

| Query                                | Expected                     | Result |
|--------------------------------------|------------------------------|--------|
| `is_beheima_species(X)`              | `{cow, sheep, goat}`         | ✅ pass |
| `bb_d_oraita_basar_scope(X)`         | `{beheima}`                  | ✅ pass |
| `bb_d_oraita_excludes(X)`            | `{chaya, of, dag}`           | ✅ pass |
| `chalav_source_unrestricted(X)`      | `{chalav}`                   | ✅ pass |
| `hermeneutic_principle_applied(R, P)`| `dibber_hakatuv_bahoveh`     | ✅ pass |
| `scope_expansion_source` count       | 9 sources (Torah → SA)       | ✅ pass |

### Pytest suite

```
.mistaber-artifacts/tests/test_yd_87_2.py — 15 passed in 4.90s
```

**Part 1 — Scope-expansion declarative facts from seif_2.hll** (6 tests):
1. `test_beheima_species_enum_populated` — s1 formal enum `{cow,sheep,goat}`
2. `test_d_oraita_basar_scope_is_beheima_category_only` — s1 boundary
3. `test_d_oraita_excludes_chaya_of_dag` — s1 exclusions
4. `test_chalav_source_unrestricted` — s2 declaration
5. `test_hermeneutic_principle_dibber_bahoveh` — s3 principle
6. `test_provenance_chain_reaches_torah_and_sa` — 9-source chain

**Part 2 — Integration: category-only facts trigger d_oraita BB in mechaber** (6 tests):

7. `test_pos_category_beheima_plus_category_chalav_triggers_d_oraita`
8. `test_s2_parity_mother_milk_vs_other_milk_indistinguishable` — two independent mixtures identical
9. `test_s1_boundary_chaya_category_not_d_oraita_bb`
10. `test_s1_boundary_of_category_not_d_oraita_bb`
11. `test_s1_boundary_dag_category_not_d_oraita_bb`
12. `test_derivation_trace_beheima_category_issur` — xclingo

**Part 3 — Meta-consistency between seif_2 metadata and base.hll behavior** (3 tests, added per reviewer Option A):

13. `test_consistency_declared_basar_scope_is_classified_d_oraita_by_base_hll`
14. `test_consistency_declared_exclusions_are_not_classified_d_oraita_by_base_hll`
15. `test_consistency_no_category_is_both_in_scope_and_excluded`

## 6. Regression (Full Suite)

```
tests/ — 706 passed, 1 failed in 2:19
```

**Failed test (unrelated):**

- `tests/engine/test_asprin.py::TestEngineQueryPreferred::test_query_preferred_uses_asprin_when_available`
  - Reason: asprin fell back to `query()` unexpectedly.
  - Scope: engine/asprin configuration, not 87:2 encoding.
  - Verified pre-existing: `git stash` + re-run on clean main — still fails.
  - Not introduced by this session.

## 6a. Honest Note on Semantic Role of `seif_2.hll`

Per ED-87-2-001 and reviewer Option A during Phase 3 review: **`seif_2.hll` is a pure metadata layer**. The d_oraita classification lives entirely in `yd_87/base.hll` (written during seif 1 encoding), and those rules do NOT reference any predicate introduced by `seif_2.hll`.

Consequences for these tests:
- **Parts 1 & 2** would pass even if `seif_2.hll` were deleted and the pipeline rebuilt — because the classification logic they exercise lives in `base.hll`. Part 2 verifies that `base.hll` behaves consistently with what 87:2 widens to, but it does not prove `seif_2.hll` *drives* that behavior.
- **Part 3** (added for this review) explicitly cross-checks that `seif_2`'s declared scope and exclusions match `base.hll`'s actual classification. If a future edit of `base.hll` drifts away from 87:2's declared scope (e.g. someone accidentally changes `is_beheima_chalav_mixture/1` to also fire on `chaya`), Part 3 will fail and surface the drift.

What `seif_2.hll` does contribute:
- **Auditable declarations** (`is_beheima_species/1`, `bb_d_oraita_basar_scope/1`, `bb_d_oraita_excludes/1`, `chalav_source_unrestricted/1`)
- **Provenance chain** (`scope_expansion_source/2`, 9 sources Torah → SA)
- **Hermeneutic tag** (`hermeneutic_principle_applied/2`)
- **Boundary input** for future `seif 87:3` encoding (which will read `bb_d_oraita_excludes/1` to identify d_rabanan cases)

This matches the user-approved "Option A" during validation review (choose metadata-only over rewiring `base.hll`).

## 7. Machloket Verification

Not applicable — SA YD 87:2 has no machloket (universal agreement on scope expansion).

## 8. Test Artifacts Generated

| File | Purpose |
|------|---------|
| `.mistaber-artifacts/tests/scenario_pos_87_2.hll` | Positive scenario (beef+milk → d_oraita) |
| `.mistaber-artifacts/tests/scenario_neg_87_2.hll` | Negative/boundary scenarios (chaya/of/dag+chalav) |
| `.mistaber-artifacts/tests/test_yd_87_2.py` | 11 pytest cases covering all decisions + integration |

All `.hll` test files include `@show` directives (holds/2 implicitly via asserts/2 and derived predicates).

## 9. Known Issues / Follow-ups

- None related to 87:2 encoding.
- Pre-existing asprin-fallback test failure noted above — should be addressed separately.

## 10. Ready for Review

All DoD checks pass. Submitting checkpoint as `pending_review` for Phase 4 (review).
