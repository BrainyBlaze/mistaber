# Encoding Report: YD 87:1 — Basar Bechalav Core Prohibition

## Summary

| Metric | Value |
|--------|-------|
| Total rules | 9 (3 new d'rabanan + 6 existing d'oraita) |
| Worlds | base, mechaber, rema |
| New predicates | 6 (cooking_method_of, is_derech_bishul, is_not_derech_bishul, bb_doraita, bb_derabanan_method, cooking_method_type) |
| New sorts | 1 (cooking_method_type) |
| Makor attributions | 20+ |
| Build status | Success |

## Files Modified/Created

| File | Action | Content |
|------|--------|---------|
| `dsl/corpus/yd_87/seif_1.hll` | **Created** | Cooking method vocabulary, d'rabanan rules, extended makor chains |
| `dsl/worlds/mechaber.hll` | Existing | D'oraita triple prohibition (lines 11-27) |
| `dsl/worlds/rema.hll` | Existing | D'oraita triple prohibition + heter(hanaah) for non-d'oraita (lines 12-34) |
| `dsl/corpus/yd_87/base.hll` | Existing | Mixture detection predicates |

## Rule Inventory

### D'oraita Rules (existing in world files)

| Rule ID | World | Predicate | Source |
|---------|-------|-----------|--------|
| r_bb_beheima_achiila | mechaber | issur(achiila, M, d_oraita) | SA YD 87:1 → Torah Shemot 34:26 |
| r_bb_beheima_bishul | mechaber | issur(bishul, M, d_oraita) | SA YD 87:1 → Torah Shemot 23:19 |
| r_bb_beheima_hanaah | mechaber | issur(hanaah, M, d_oraita) | SA YD 87:1 → Torah Devarim 14:21 |
| r_rema_bb_beheima_achiila | rema | issur(achiila, M, d_oraita) | SA YD 87:1 → Torah Shemot 34:26 |
| r_rema_bb_beheima_bishul | rema | issur(bishul, M, d_oraita) | SA YD 87:1 → Torah Shemot 23:19 |
| r_rema_bb_beheima_hanaah | rema | issur(hanaah, M, d_oraita) | SA YD 87:1 → Torah Devarim 14:21 |

### D'rabanan Rules (new in seif_1.hll)

| Rule ID | World | Predicate | Condition |
|---------|-------|-----------|-----------|
| r_bb_beheima_sheria_achiila | base | issur(achiila, M, d_rabanan) | bb_derabanan_method(M) |
| r_bb_beheima_sheria_bishul | base | issur(bishul, M, d_rabanan) | bb_derabanan_method(M) |
| r_bb_beheima_sheria_hanaah | base | issur(hanaah, M, d_rabanan) | bb_derabanan_method(M) |

### Rema-Specific Rules (existing)

| Rule ID | World | Predicate | Condition |
|---------|-------|-----------|-----------|
| r_rema_bb_hanaah_non_doraita | rema | heter(hanaah, M) | basar_chalav_madrega(M, d_rabanan) |

## Decision Traceability Matrix

| Decision ID | Type | Choice | HLL Rules Affected |
|-------------|------|--------|--------------------|
| ED-87-1-001 | event_identification | Triple prohibition (3 separate rules) | r_bb_beheima_{achiila,bishul,hanaah} + sheria variants |
| ED-87-1-002 | feature_selection | food_type + cooking_method + mixture | cooking_method_of/2, is_derech_bishul/1 |
| ED-87-1-003 | category_assignment | Two-level (d'oraita/d'rabanan) | bb_doraita/1, bb_derabanan_method/1 |
| ED-87-1-004 | boundary_case | Per commentaries (Shach, GRA) | cooking_method_type enum, is_not_derech_bishul/1 |

## Encoding Notes

1. Existing mechaber.hll/rema.hll rules for d'oraita now apply to mixtures `M` that satisfy `bb_doraita(M)`, i.e., both `is_beheima_chalav_mixture(M)` and `is_derech_bishul(M)`. When no `cooking_method_of/2` fact is present for `M`, `is_derech_bishul(M)` (and thus `bb_doraita(M)`) is assumed by default, reflecting the halachic default that basar bechalav is about cooking.
2. The new `seif_1.hll` adds explicit refinement for non-cooking methods (sheria, kavush, maliach): these are modeled via `cooking_method_of/2` and `is_not_derech_bishul/1`, and then picked out by `bb_derabanan_method(M)` so that such mixtures get d'rabanan status instead of d'oraita.
3. The `bb_doraita(M)` predicate explicitly marks mixtures that are d'oraita-level when the cooking method is known or defaults to derech bishul; mixtures explicitly tagged with `is_not_derech_bishul(M)` are excluded from `bb_doraita(M)` and handled by the d'rabanan rules.
4. Extended makor chains connect each rule back through Tur - Rambam - Chullin 115b - Torah, with specific Torah verses per prohibition type.
