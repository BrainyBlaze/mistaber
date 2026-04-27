# Encoding Report: YD 87:5 — Eggs in Poultry with Dairy

## Summary

| Metric | Value |
|--------|-------|
| Total rules | 3 |
| Worlds | mechaber |
| New predicates | 10 |
| New sorts | 0 |
| Makor attributions | 5 |
| Build status | Success (0 errors, 33 files) |

## Files Created

| File | Action | Content |
|------|--------|---------|
| `dsl/corpus/yd_87/seif_5.hll` | **Created** | 3 rule blocks, 10 `@declare`, 4 `@encoding_note` |
| `ontology/corpus/yd_87/seif_5.lp` | **Generated** | Compiled ASP output |
| `dsl/vocabulary/base.yaml` | **Updated** | 10 new predicates registered |
| `ontology/meta.lp` | **Regenerated** | Updated predicate metadata |

## Rule Inventory

| Rule ID | World | Head predicate | Condition | Madrega |
|---------|-------|----------------|-----------|---------|
| `r_bb_seif5_gmurah_heter` | mechaber | `heter(achiila, M)` | `is_gmurah_egg_mixture(M)` | d_rabanan |
| `r_bb_seif5_yolkonly_issur` | mechaber | `issur(achiila, M, d_rabanan)` | `is_yolk_only_egg_mixture(M)` | d_rabanan |
| `r_bb_seif5_after_alone_heter` | mechaber | `heter(achiila, E)` | `no_basar_waiting_restriction(E)` | d_rabanan |

## New Predicates

| Predicate | Arity | Type | Description |
|-----------|-------|------|-------------|
| `is_beitza_of` | 1 | CWA input | Food is an egg found inside a slaughtered bird |
| `egg_has_white` | 1 | CWA input | Egg has developed white (chalbon) |
| `egg_has_yolk` | 1 | CWA input | Egg has developed yolk (chalmon) |
| `is_embedded_beitza` | 1 | CWA input | Egg is still embedded in sinews |
| `eaten_beitza_alone` | 1 | CWA input | Egg was eaten alone (without dairy) |
| `gmurah` | 1 | CWA derived | Complete egg: has both white and yolk |
| `beitza_qualifies_as_basar` | 1 | CWA derived | Egg treated as basar ha'of for dairy prohibition |
| `is_gmurah_egg_mixture` | 1 | CWA derived | Mixture contains a gmurah egg + dairy |
| `is_yolk_only_egg_mixture` | 1 | CWA derived | Mixture contains a yolk-only egg + dairy |
| `no_basar_waiting_restriction` | 1 | CWA derived | No meat-meal waiting restriction applies |

## Key Design Decisions

### Qualifier-Predicate Pattern (Variant C)

The egg's `food_category` is left unchanged. A derived predicate marks yolk-only eggs as normatively equivalent to basar ha'of:

```prolog
gmurah(E) :- is_beitza_of(E), egg_has_white(E), egg_has_yolk(E).
beitza_qualifies_as_basar(E) :- is_beitza_of(E), not gmurah(E).
```

This reflects the SA's language «נחשבת כבשר» without ontological conflation.

### Embedding in Sinews

`is_embedded_beitza(E)` is declared as a vocabulary predicate but deliberately excluded from the `gmurah` rule. SA explicitly rules: «אע"פ שהיא מעורה בגידים הרי זה גמורה ומותר» — embedding does not affect the complete egg's mutar status.

### Forbidden Event = Achiila (ED-87-5-001)

The SA's phrase «אסור לבשלם בחלב» is imprecise (Shach 87:11). The prohibition is on eating the result, not on the cooking itself. Only `issur(achiila)` is asserted; `issur(bishul)` is not generated.

## Makor Chain

| Rule | Primary | Supporting |
|------|---------|-----------|
| `r_bb_seif5_gmurah_heter` | `sa("yd:87:5")` | `rambam("maachalot_asurot:9:5")`, `gemara("beitzah:6b")` |
| `r_bb_seif5_yolkonly_issur` | `sa("yd:87:5")` | — (KL-87-5-001: Rashba depth pending) |
| `r_bb_seif5_after_alone_heter` | `sa("yd:87:5")` | — (KL-87-5-002: Shach 87:12 pending) |

## Test Results

| Test | Result |
|------|--------|
| `test_r1_gmurah_egg_mutar_with_dairy` | PASS |
| `test_r1_embedded_gmurah_still_mutar` | PASS |
| `test_r1_no_basar_qualifies_for_gmurah` | PASS |
| `test_r2_yolk_only_egg_assur_with_dairy` | PASS |
| `test_r2_madrega_is_d_rabanan_not_d_oraita` | PASS |
| `test_r3_after_eating_alone_dairy_permitted` | PASS |
| `test_r3_not_triggered_without_eaten_alone` | PASS |
| `test_egg_without_yolk_also_not_gmurah` | PASS |
| **Total** | **8/8** |

## Encoding Decisions

| ID | Type | Confidence |
|----|------|-----------|
| ED-87-5-001 | event_identification | definitive |
| ED-87-5-002 | feature_selection | definitive |
| ED-87-5-003 | category_assignment | definitive |
| ED-87-5-004 | boundary_case | definitive |

Full records in `encoding-decisions.yaml`.
