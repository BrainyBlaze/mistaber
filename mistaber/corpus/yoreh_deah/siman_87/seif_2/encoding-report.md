# HLL Encoding Report — Shulchan Arukh, Yoreh De'ah 87:2

**Topic:** Scope expansion of "kid" and "mother's milk" in the basar bechalav prohibition
**Session:** 687d3b39-20f1-487b-afec-b18588f75241
**Date:** 2026-04-14
**Phase:** 2 (hll-encode)
**HLL source:** `mistaber/dsl/corpus/yd_87/seif_2.hll`
**Compiled output:** `mistaber/ontology/corpus/yd_87/seif_2.lp`
**Build status:** ✅ Clean (28 .hll → .lp, no warnings)

## 1. Encoding Strategy

SA YD 87:2 is a **meta-rule**, not a normative rule. It specifies the intended scope of the terms `גדי` (kid) and `חלב אמו` (mother's milk) in the threefold prohibition of 87:1. Accordingly, per **ED-87-2-001** and **ED-87-2-003**, this encoding:

- Does **NOT** add new `asserts(W, issur(...))` atoms.
- Does **NOT** attach a `madrega` — the widened scope is inherited from 87:1's existing `r_bb_beheima_*` rules (d_oraita).
- Emits **declarative facts** (`is_beheima_species/1`, `bb_d_oraita_basar_scope/1`, `chalav_source_unrestricted/1`) that formalize the category widening.
- Emits **metadata** (`hermeneutic_principle_applied/2`, `scope_expansion_source/2`) for auditable provenance.

## 2. Vocabulary Introduced

### Sorts (2)

| Sort                        | Domain          | Purpose                                                      |
|-----------------------------|-----------------|--------------------------------------------------------------|
| `beheima_species`           | classification  | Kosher beheima species covered by Torah term גדי             |
| `hermeneutic_principle_type`| meta            | Classical hermeneutic principles (derashot)                  |

### Enums (2)

| Enum                          | Values                              |
|-------------------------------|-------------------------------------|
| `beheima_species`             | `cow`, `sheep`, `goat`              |
| `hermeneutic_principle_type`  | `dibber_hakatuv_bahoveh`            |

### Predicates (7)

| Predicate                             | Arity | Hebrew                           | Role                                      |
|---------------------------------------|------:|----------------------------------|-------------------------------------------|
| `is_beheima_species/1`                | 1     | מין_בהמה                         | Declares cow/sheep/goat as beheima        |
| `chalav_source_unrestricted/1`        | 1     | מקור_חלב_לא_מוגבל                | Declares chalav has no source restriction |
| `hermeneutic_principle_applied/2`     | 2     | כלל_דרש_חל                       | Metadata: principle applied to rule       |
| `scope_expansion_source/2`            | 2     | מקור_הרחבת_תחום                  | Provenance chain for scope expansion      |
| `bb_d_oraita_basar_scope/1`           | 1     | תחום_בשר_בב_דאורייתא             | Included basar categories (d_oraita)      |
| `bb_d_oraita_chalav_scope/1`          | 1     | תחום_חלב_בב_דאורייתא             | Included chalav categories (d_oraita)    |
| `bb_d_oraita_excludes/1`              | 1     | חוץ_מתחום_בב_דאורייתא            | Explicitly excluded categories (→ 87:3)   |

## 3. Decision Traceability Matrix

| Decision ID   | Type                  | Choice                                                  | HLL Rules / Predicates                                                                 |
|---------------|-----------------------|---------------------------------------------------------|----------------------------------------------------------------------------------------|
| ED-87-2-001   | event_identification  | Meta-rule scope-expansion                               | `scope_expansion_source/2`, `hermeneutic_principle_applied/2`                          |
| ED-87-2-002   | feature_selection     | beheima_species enum + chalav_source_independent        | `is_beheima_species/1`, `chalav_source_unrestricted/1`                                 |
| ED-87-2-003   | category_assignment   | Definitional rule (no madrega)                          | No `@rule`/`@madrega` — inherits d_oraita from 87:1                                    |
| ED-87-2-004   | boundary_case         | IN beheima×any-chalav; OUT chaya/of/dag, tamei milk     | `bb_d_oraita_basar_scope/1`, `bb_d_oraita_chalav_scope/1`, `bb_d_oraita_excludes/1`    |

Every decision is referenced from at least one `@encoding_note` inside `seif_2.hll`. See `encoding-mapping-YD-87-2.yaml` for line-level cross-references.

## 4. Statement → Rule Mapping

| Statement | Hebrew                                               | Type                    | Facts Generated                                                                                                         |
|-----------|------------------------------------------------------|-------------------------|-------------------------------------------------------------------------------------------------------------------------|
| s1        | גדי לאו דוקא דהוא הדין שור שה ועז                    | DEFINITIONAL_EXPANSION  | `is_beheima_species(cow/sheep/goat)`, `bb_d_oraita_basar_scope(beheima)`, `bb_d_oraita_excludes(chaya/of/dag)`          |
| s2        | ולא שנא בחלב אם לא שנא בחלב אחרת                     | DEFINITIONAL_EXPANSION  | `chalav_source_unrestricted(chalav)`, `bb_d_oraita_chalav_scope(chalav)`                                                |
| s3        | אלא שדבר הכתוב בהווה                                 | HERMENEUTIC_PRINCIPLE   | `hermeneutic_principle_applied(r_yd87_2_scope_expansion, dibber_hakatuv_bahoveh)`                                       |

Total facts: **19** (9 category/boundary facts + 1 hermeneutic + 9 provenance).

## 5. World Scoping

- **base** — all facts. No world-specific overrides.
- **mechaber / rema** — no new rules (the seif has no Rema gloss and no machloket).

Rationale: SA YD 87:2 is universally accepted. No authority disputes the scope expansion; the Gemara itself (Chullin 113b/114a) is its proof. Encoding in `base` makes the widened scope available to every world via Kripke accessibility.

## 6. Machloket

**None.** See `corpus-sources-YD-87-2.yaml` for full analysis. No Rema gloss on 87:2; no Rishonim or Acharonim dispute the expansion.

## 7. Makor / Provenance

Nine `scope_expansion_source/2` facts document the full derivation chain:

```
torah(shemot:23:19)       ──┐
torah(shemot:34:26)       ──┤  three parallel verses
torah(devarim:14:21)      ──┘
mishnah(chullin:8:1)      ─── mishnaic general rule
gemara(chullin:113b)      ─── meat-side derashah
gemara(chullin:114a)      ─── milk-side derashah (per Beur HaGra)
rambam(ma:9:3)            ─── codification
tur(yd:87)                ─── direct parallel phrasing
sa(yd:87:2)               ─── THIS SEIF
```

## 8. Pre-Compile Validation

| Check                                   | Status   | Notes                                                              |
|-----------------------------------------|----------|--------------------------------------------------------------------|
| Build pipeline (`python -m mistaber.dsl.build`) | ✅ pass | 28 files compiled, no errors, no warnings                          |
| Sort declarations valid                 | ✅ pass  | `classification` and `meta` are valid domains                      |
| Enum values unique                      | ✅ pass  | 4 enum values, none collide with existing                          |
| Predicate registry updated              | ✅ pass  | 7 new predicates appear in `base.yaml`                             |
| No `@rule` without `@makor`/`@madrega`  | ✅ n/a   | No `@rule` blocks used (definitional facts)                        |
| All `@encoding_note` cross-ref decisions| ✅ pass  | All 5 `@encoding_note` directives reference ED-87-2-001..004       |
| No undeclared predicates                | ✅ pass  | All predicates used are registered                                 |
| No world conflicts                      | ✅ pass  | Only `base` referenced (implicitly)                                |

## 9. Integration with 87:1

The existing `mistaber/dsl/corpus/yd_87/base.hll` already contains:

```prolog
is_beheima_chalav_mixture(M) :-
    mixture_has_basar(M, beheima),
    mixture_has_chalav(M).

basar_chalav_madrega(M, d_oraita) :-
    is_beheima_chalav_mixture(M).
```

These rules implicitly absorb the scope expansion of 87:2:
- `mixture_has_basar(M, beheima)` fires for any food with `food_type(F, beheima)`, regardless of specific species — matching the "ox/sheep/goat" expansion of s1.
- `mixture_has_chalav(M)` fires for any dairy, regardless of source animal — matching s2.

The new `seif_2.hll` does not override these; it **documents** why they are correct and provides inspectable provenance.

## 10. Output Files

| File                                                                                  | Kind     |
|---------------------------------------------------------------------------------------|----------|
| `mistaber/dsl/corpus/yd_87/seif_2.hll`                                                | HLL src  |
| `mistaber/ontology/corpus/yd_87/seif_2.lp`                                            | Compiled |
| `.mistaber-artifacts/encoding-report-YD-87-2.md`                                      | Report   |
| `.mistaber-artifacts/encoding-mapping-YD-87-2.yaml`                                   | Mapping  |

## 11. Rules Summary

- **Total rules / facts:** 19
- **`@rule` blocks:** 0 (intentional — definitional)
- **`asserts(...)` rules:** 0 (delegated to 87:1)
- **`override(...)` rules:** 0 (no machloket)
- **`@declare`d predicates:** 7
- **Worlds:** [base]
- **Madrega entries:** 0 (inherited from 87:1)
- **Machloket entries:** 0

## 12. Next Step

Ready for Phase 3 (validate) — compile rules (already succeeded), run semantic checks, generate test scenarios (positive: beheima+any-chalav d_oraita; negative: chaya+chalav NOT d_oraita; boundary: kosher beheima with tamei milk NOT d_oraita BB).
