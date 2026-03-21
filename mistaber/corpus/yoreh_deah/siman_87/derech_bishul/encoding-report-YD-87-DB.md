# Encoding Report: YD 87 — Derech Bishul

## Summary
Atomic package of 4 file changes encoding derech bishul as a condition for de-oraita basar bechalav.

## Files Modified/Created

| File | Action | Lines | Description |
|------|--------|-------|-------------|
| `dsl/schema/sorts.hll` | Modified | +6 | 3 new sorts + 3 new enums |
| `dsl/corpus/yd_87/derech_bishul.hll` | **Created** | 190 | Core encoding: 16 predicates, 5 architecture levels |
| `dsl/worlds/mechaber.hll` | Modified | +3 | Added `is_bishul_act(M, mechaber)` to 3 beheima rules |
| `dsl/interpretations/shita_rashba.hll` | **Created** | 104 | Rashba interpretation: restricts_scope + kli_sheni |

## Rules Count
- **New rules**: 9 (3 bekhol_inyan + 3 rashba gezera + 3 rashba override)
- **Modified rules**: 3 (beheima achiila/bishul/hanaah)
- **Derived rules**: 6 (is_bishul_act, is_safek_bishul_act x3, unclassified_method, encoding_gap)
- **Meta facts**: 1 (blocked_limud)
- **Total**: 19

## Worlds Affected
- **base**: classification consensus (bishul_al_ha_esh=vadai_ken, tzonein=vadai_lo, 3 safek)
- **mechaber**: modified beheima rules + positive d_rabanan bekhol_inyan
- **shita_rashba**: @interprets mechaber, restricts_scope + kli_sheni boundary

## New Predicates (16)

| Predicate | Arity | Level | Hebrew |
|-----------|-------|-------|--------|
| cooking_method_of | 2 | 0 (physical) | אופן_בישול_של |
| unknown_cooking_method | 1 | 0 (physical) | אופן_בישול_לא_ידוע |
| vessel_used | 2 | 0 (physical) | כלי_ששימש |
| derech_bishul_class | 2 | 1 (classification) | סיווג_דרך_בישול |
| derech_bishul_safek | 2 | 1 (classification) | ספק_דרך_בישול |
| safek_applicability | 2 | 1 (classification) | ספק_יישום |
| is_bishul_act | 2 | 2 (derived) | מעשה_בישול |
| is_safek_bishul_act | 3 | 2 (derived) | ספק_מעשה_בישול |
| safek_issur | 4 | 4 (normative) | ספק_איסור |
| encoded_method | 1 | meta | שיטה_מקודדת |
| unclassified_method | 3 | 2 (derived) | שיטה_לא_מסווגת |
| encoding_gap | 3 | meta | פער_קידוד |
| blocked_limud | 3 | 3 (limiter) | לימוד_חסום |
| gezera | 2 | 4 (normative) | גזירה |
| gezera_applicable | 2 | 4 (derived) | גזירה_חלה |
| tzonen_interaction | 1 | helper | אינטראקציה_צוננת |

## Decision Traceability

| Decision ID | Type | HLL Location |
|-------------|------|-------------|
| ED-87-DB-001 | event_identification | derech_bishul.hll:11,12,101,141 |
| ED-87-DB-002 | feature_selection | derech_bishul.hll:11,12,89 |
| ED-87-DB-003 | category_assignment | derech_bishul.hll:143; shita_rashba.hll:14,15 |
| ED-87-DB-004 | boundary_case | derech_bishul.hll:97; shita_rashba.hll:15 |

## Build Results
- **Files compiled**: 29
- **Predicates registered**: 281
- **Warnings**: 2 (intentional holds negation for gap detection)
- **Errors**: 0

## Architecture Validation
- [x] Two functions (Definer + Limiter) — separate predicates
- [x] M not E — compatible with existing issur(Action, M, Madrega)
- [x] Additive Kripke — uses asserts/holds/override mechanism
- [x] Positive d_rabanan — NOT derived from NOT
- [x] Rashba restricts_scope — overrides flat d_rabanan via override/3
- [x] encoding_gap — unclassified ≠ heter
- [x] Atomic package — no intermediate state
