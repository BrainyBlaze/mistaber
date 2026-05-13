---
phase: hll-encode
reference: "YD 87:2"
session_id: "687d3b39-20f1-487b-afec-b18588f75241"
validated_at: "2026-04-14T00:00:00+00:00"
passed: true
---

# HLL Encode Validation Report: YD 87:2

## Summary
- **Reference:** YD 87:2
- **Phase:** hll-encode
- **Session:** 687d3b39-20f1-487b-afec-b18588f75241
- **Status:** PASSED

## Encoding Verification

### New HLL File
- `mistaber/dsl/corpus/yd_87/seif_2.hll` created

### Vocabulary Directives
- `@sort(beheima_species, classification, ...)` — new sort declared
- `@enum(beheima_species, [cow, sheep, goat])` — enum declared
- `@declare` present for all 6 new predicates:
  - `is_beheima_species`, `chalav_source_unrestricted`, `hermeneutic_principle_applied`,
    `scope_expansion_source`, `bb_d_oraita_basar_scope`, `bb_d_oraita_excludes`

### Rule Metadata
- No `@rule`/`@makor`/`@madrega` blocks — intentional per ED-87-2-001 and ED-87-2-003
- 5 `@encoding_note` directives cross-referencing ED-87-2-001 through ED-87-2-004

### DSL Build
- `python -m mistaber.dsl.build`: SAT, 38 files, 350 predicates, 0 errors, 0 warnings

### Decision Cross-References
- ED-87-2-001: @encoding_note at seif_2.hll:26 and seif_2.hll:79
- ED-87-2-002: @encoding_note at seif_2.hll:54 and seif_2.hll:70
- ED-87-2-003: @encoding_note at seif_2.hll:27
- ED-87-2-004: @encoding_note at seif_2.hll:54 and seif_2.hll:70

## Artifacts Generated
- mistaber/dsl/corpus/yd_87/seif_2.hll
- encoding-report.md
- encoding-mapping.yaml

## Notes
- hll-encode phase executed in session 687d3b39 (prior to validation session 35a28240).
  This report reconstructed from session metadata and current corpus artifacts.
