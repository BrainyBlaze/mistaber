---
phase: hll-encode
passed: true
validated_at: "2026-06-04T04:00:00Z"
validator: "encoding-validator"
items:
  - key: new_hll_file_exists
    passed: true
    detail: "mistaber/dsl/corpus/yd_87/seif_9.hll created (178 lines)"
  - key: world_rule_makor_madrega_present
    passed: true
    detail: "@world(base), 6 @rule blocks (7 after HAL-2 at review), @makor on all rule blocks, @madrega(d_oraita) on Rema tzalul issur rules"
  - key: every_predicate_declared
    passed: true
    detail: "4 new @declare directives: mixture_has_chalav_keivah, is_chalav_keivah_mixture, is_chalav_keivah_karush_mixture, is_chalav_keivah_tzalul_mixture"
  - key: dsl_build_succeeds
    passed: true
    detail: "python -m mistaber.dsl.build: 40 files, 0 warnings, SAT"
  - key: decision_crossrefs_present
    passed: true
    detail: "ED-87-9-001 through ED-87-9-003 referenced in @encoding_note directives"
  - key: base_hll_guard_extension
    passed: true
    detail: "base.hll updated with ED-87-9-003 guard: chalav_keivah, _karush, _tzalul excluded from mixture_has_chalav/1"
  - key: sorts_hll_enum_updated
    passed: true
    detail: "dsl/schema/sorts.hll: chalav_keivah, chalav_keivah_karush, chalav_keivah_tzalul added to food_category enum"
  - key: min_five_notes
    passed: true
    detail: "6 session notes logged during hll-encode phase"
findings_summary: >-
  All hll-encode DoD items passed. 6 rules compiled (7 after HAL-2 review fix).
  Build clean (0 warnings). All predicates declared. Decision cross-references present.
  Guard extension in base.hll correctly isolates chalav_keivah subtypes.
---

# Validation Report — hll-encode — YD 87:9 (Chalav Keivah)

## Compilation
- `python -m mistaber.dsl.build`: 40 files, 0 warnings
- 3 new food_category enum values
- 4 new @declare predicates
- Guard extension in base.hll (ED-87-9-003)

## Rules (7 total after HAL-2)
| Rule ID | World | Madrega |
|---------|-------|---------|
| r_keivah_mechaber_heter_bishul | mechaber | — |
| r_keivah_mechaber_heter_achiila | mechaber | — |
| r_keivah_mechaber_heter_hanaah | mechaber | — |
| r_rema_keivah_karush_heter | rema | — |
| r_rema_keivah_tzalul_issur_bishul | rema | d_oraita |
| r_rema_keivah_tzalul_issur_achiila | rema | d_oraita |
| r_rema_keivah_tzalul_issur_hanaah | rema | d_oraita (HAL-2) |

## Decision Cross-References
- ED-87-9-001 → @encoding_note at r_keivah_mechaber_heter_bishul
- ED-87-9-002 → @encoding_note at karush/tzalul predicate declarations
- ED-87-9-003 → @encoding_note at category section + base.hll guard
- ED-87-9-004 → @encoding_note at r_rema_keivah_karush_heter and tzalul issur rules
