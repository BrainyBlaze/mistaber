# Encoding Report — YD 87:7
**Session:** yd_87-7 | **Date:** 2026-04-30 | **Phase:** hll-encode

## File Generated
`mistaber/dsl/corpus/yd_87/seif_7.hll` — 233 lines compiled

## New Vocabulary

### Sort
| Sort | Domain | Values |
|------|--------|--------|
| `food_part_type` | classification | shlil, ben_pekua, shilya, or_behema, gidin, atzamot, ikrei_karnayim, tlafayim_rakhim, or_shlil, or_tachat_alya, or_beit_haboshet, **moach** |
| `bone_texture` | classification | **kashim, rakhim** |

*Note: `moach` added during validate phase (ED-87-7-005) — 12 enum values. `bone_texture` added during review phase (ED-87-7-006) — 2 enum values. Total new enum values: 14.*

### Food Category
| Category | Added To | Role |
|----------|----------|------|
| `non_basar_behema_part` | `food_category` enum in sorts.hll | Exempt animal parts (SA 87:7 patur list) — d'rabanan only |

### Declared Predicates (16 new)
| Predicate | Arity | Role |
|-----------|-------|------|
| `food_part_type` | 2 | Part subtype marker |
| `is_shlil` | 1 | Fetal tissue marker (shlil + ben_pekua) |
| `is_basar_for_bb` | 1 | True iff food counts as basar for d'oraita BB |
| `is_non_basar_part` | 1 | Exempt part marker |
| `is_special_skin` | 1 | Rambam MA 4:21 three special skins |
| `usually_has_marrow` | 1 | Bone type usually contains marrow |
| `is_hollow_bone` | 1 | CWA marker: bone is hollow (has marrow cavity) — required for hollow-bone reasoning (ED-87-7-006) |
| `mixture_has_non_basar_part` | 1 | Mixture detection |
| `is_non_basar_part_chalav_mixture` | 1 | Mixture type → d'rabanan |
| `is_special_skin_chalav_mixture` | 1 | Mixture type → safek d'oraita |
| `is_hollow_bone_mixture` | 1 | Hollow bone in dairy |
| `is_marrow_safek_doraita` | 1 | Hollow bone with marrow → safek d'oraita |
| `is_moach` | 1 | **Added ED-87-7-005** — Explicit marrow (מוח); `food_type(F, beheima)` derived → d'oraita (AH 87:29) |
| `bone_texture` | 2 | **Added ED-87-7-006** — Hardness of bone: kashim or rakhim. Determines requires_shishim_bitul |
| `mixture_has_soft_bone` | 1 | **Added ED-87-7-006** — Mixture contains soft bone (atzamot + bone_texture rakhim) |
| `requires_shishim_bitul` | 1 | **Added ED-87-7-006** — Soft bone in dairy: 60× bitul required bedieved (AH 87:29, ashk_ah world) |

## Rules Encoded

### Worlds Covered
- `mechaber` — core SA 87:7 rules (d'oraita inheritance for shlil; d'rabanan for exempt list; safek for skins + bones)
- `rema` — same as mechaber (no gloss on SA 87:7)
- `ashk_ah` — same + explicit ben_pekua d'oraita (AH §28)

### Rule Count
| World | Rules |
|-------|-------|
| mechaber | 7 |
| rema | 7 |
| ashk_ah | 6 |
| **Total** | **20** |

*Note: ashk_ah gained 1 rule — `r_soft_bone_requires_shishim_ashk_ah` (ED-87-7-006, added during review phase)*

### Key Design Choices
- **Shlil inherits beheima**: No separate d'oraita rules in seif_7.hll — shlil has `food_type(F, beheima)` → `is_beheima_chalav_mixture` fires → d'oraita from mechaber.hll activates automatically (ED-87-7-001)
- **is_basar_for_bb**: Derived simply as `food_type(F, beheima)` — covers shlil, excludes non_basar_behema_part (ED-87-7-002)
- **non_basar_behema_part**: New food category — NOT beheima → does NOT trigger is_beheima_chalav_mixture → d'oraita rules do NOT fire (ED-87-7-003)
- **Special skins**: Both d'rabanan (via non_basar_behema_part baseline) AND safek d'oraita (via is_special_skin_chalav_mixture) — engine resolves to stricter madrega (ED-87-7-004b)
- **Marrow safek**: Conditional — only fires when `usually_has_marrow(B)` is asserted for the specific bone (ED-87-7-004c)
- **Moach (ED-87-7-005)**: Explicit marrow as `food_part_type(F, moach)` → `is_moach(F)` → `food_type(F, beheima)` → d'oraita directly. Distinct from the safek path (hollow bone + usually_has_marrow). AH 87:29: moach = basar mamash = d'oraita. Added during validate phase; Variant B (OWA via safek.hll) rejected — architectural inconsistency with corpus.
- **bone_texture + requires_shishim_bitul (ED-87-7-006)**: AH 87:29 distinguishes bitul thresholds by bone hardness. Soft bone (rakhim) → `requires_shishim_bitul` (ashk_ah world); hard bone (kashim) → CWA: no assertion. Both remain d'rabanan for issur level. SA 87:7 does not address bitul; AH's own ruling (ken nire li). Added during review phase.

## Compilation
```
Build complete. 0 warnings (after adding non_basar_behema_part to food_category enum)
38 .hll files compiled.
```

## Tests
| Test File | Tests | Status |
|-----------|-------|--------|
| `.mistaber-artifacts/tests/test_yd_87_7.py` | 33 | ✅ ALL PASS |
| `tests/` (full suite) | 765 | ✅ ALL PASS |

### Test Coverage
1. Shlil + chalav = d'oraita (mechaber) — achiila, bishul, hanaah
2. Ben pekua is classified as is_shlil
3. Ben pekua d'oraita in ashk_ah world (AH §28)
4. Shilya = d'rabanan only (no d'oraita)
5. Shilya heter hanaah (Rema 87:1)
6. Hard bones (atzamot) = d'rabanan
7. or_shlil = safek d'oraita (achiila + hanaah)
8. Hollow bone + usually_has_marrow = safek d'oraita
9. Bone without usually_has_marrow = NO safek d'oraita
10. is_basar_for_bb true for shlil (beheima)
11. is_non_basar_part true for shilya; is_basar_for_bb false

## Cross-Reference: Encoding Decisions → @encoding_note IDs
| Decision | @encoding_note in seif_7.hll |
|----------|------------------------------|
| ED-87-7-001 | ✅ |
| ED-87-7-002 | ✅ |
| ED-87-7-003 | ✅ |
| ED-87-7-004a | ✅ |
| ED-87-7-004b | ✅ |
| ED-87-7-004c | ✅ |
