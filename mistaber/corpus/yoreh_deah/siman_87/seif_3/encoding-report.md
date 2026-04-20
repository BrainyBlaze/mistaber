# HLL Encoding Report — YD 87:3

**Reference:** Shulchan Arukh, Yoreh De'ah 87:3
**Date:** 2026-04-15
**Session:** 687d3b39-20f1-487b-afec-b18588f75241

## Summary

Encoded YD 87:3 (scope of basar bechalav, species classification, Rema's almond-milk maras-ayin). Introduced 17 new predicates, added `chagav` to `food_category` enum, created 1 new world (`bach`), and corrected a pre-existing encoding error (the erroneous fish-dairy-sakana rule, per Taz 87:3's textual correction).

## Files Modified

| File | Change | New Rule Blocks |
|---|---|---|
| `mistaber/dsl/schema/sorts.hll` | Added `chagav` to `food_category` enum, added `subcategory(chagav, basar)`, `food_category(chagav).` | 0 (schema) |
| `mistaber/dsl/corpus/yd_87/seif_3.hll` | **NEW** — shared structural vocabulary + helpers (no normative dag/chagav heter; those are in mechaber/rema worlds) | 7 |
| `mistaber/dsl/worlds/mechaber.hll` | Removed erroneous `r_bb_dag_sakana`; added dag-full-heter, chagav-full-heter, tamei-tahor-heter | 8 |
| `mistaber/dsl/worlds/rema.hll` | Simplified dag rules (no override needed); added almond-milk maras-ayin rules | 11 |
| `mistaber/dsl/worlds/bach.hll` | **NEW** — Bach Kripke world (inherits from mechaber); adds d'rabbanan BB for tamei+tahor | 3 |
| `mistaber/dsl/worlds/minhag_ashk_fish_dairy.hll` | **NEW** — Minhag Kripke world for Ashkenazi fish-dairy avoidance + epistemic provenance | 2 |
| **TOTAL 87:3-specific rule blocks** | | **29** |

## Decision Traceability Matrix

| Decision ID | Type | Choice | HLL Rules Affected |
|---|---|---|---|
| ED-87-3-001 | event_identification | Mixture-centric predicates | `is_tamei_tahor_cross_mixture/1`, `is_chagav_chalav_mixture/1`, `is_beheima_substitute_mixture/1`, `is_of_substitute_mixture/1` |
| ED-87-3-002 | feature_selection | species × kashrut_status × action | `kashrut_status/2`, `has_tahor_basar/1`, `has_tamei_basar/1`, `has_tahor_chalav/1`, `has_tamei_chalav/1` |
| ED-87-3-003 | category_assignment | Mechaber canonical + Bach layer | Removed `r_bb_dag_sakana`; added `r_bb_tamei_tahor_heter_*_mechaber`; `interpretations/bach.hll` |
| ED-87-3-004 | boundary_case | chagav≈dag, almond-milk=parve substance | `chagav` added to enum; `r_bb_chagav_full_heter_*`; `is_chalav_substitute/1`, `substance_origin/2` |
| ED-87-3-005 | category_assignment | maras_ayin as warning atom | `requires_maras_ayin_marker/2` (derived=true); `r_rema_bb_beheima_substitute_maras_ayin` |

## Encoding Highlights

### 1. Correction of Pre-Existing Encoding Error
The prior `r_bb_dag_sakana` rule (asserting sakana for fish+dairy in mechaber world) was based on Beit Yosef's textual corruption which Taz 87:3 explicitly corrects. Per ED-87-3-003, we removed the sakana rule and now encode dag-chalav as **fully mutar** in Mechaber and Rema worlds (base world contains only shared structural facts — normative asserts belong in individual posek worlds).

### 2. Tamei-Tahor Cross Mixture
SA YD 87:3 states such a mix is "mutar b'vishul u'v'hanaah." Shach 87:3:1 rejects Bach's chumra that would add a d'rabbanan-BB layer. Canonical worlds (mechaber, rema) now correctly assert heter for bishul + hanaah. Achiila remains forbidden (but NOT asserted as such) because the food is already issur as tamei per se — this is handled outside BB reasoning and therefore correctly not touched here.

### 3. Rema's Almond-Milk Maras-Ayin (Warning-Atom Semantics)
Per ED-87-3-005, `requires_maras_ayin_marker/2` is a **warning atom** emitted alongside `heter/2`, NOT an integrity constraint. Queries on `heter(bishul, M)` in the rema world return true regardless of marker presence; separate queries on `requires_maras_ayin_marker(M, beheima)` expose the l'chatchila marker requirement as an observable signal for UI/explain.

### 4. Bach Interpretation Layer
A new `bach` world (inheriting from mechaber) encodes Bach's minority opinion that tamei+tahor triggers d'rabbanan-BB — preserving nafka-mina implications for sisters siman 92 (chanan) and siman 110 (chatichah hareuyah lehitkabed) without polluting canonical Mechaber pesak.

## Validation

Runtime sanity tests (13/13 passed via `MistaberEngine.analyze`):

| # | Test | Result |
|---|---|---|
| T1 | beheima+chalav (mechaber) → issur achiila d'oraita | PASS |
| T2a | dag+chalav (mechaber) → heter bishul | PASS |
| T2b | dag+chalav (mechaber) → NO sakana asserted | PASS |
| T3a | tamei+tahor mix detection | PASS |
| T3b | tamei+tahor (mechaber) → heter bishul | PASS |
| T4a | beheima+almond-milk (rema) → substitute-mixture detected | PASS |
| T4b | beheima+almond-milk (rema) → heter bishul | PASS |
| T4c | beheima+almond-milk (rema) → requires_maras_ayin_marker warning | PASS |
| T5a | of+almond-milk (rema) → substitute-mixture detected | PASS |
| T5b | of+almond-milk (rema) → heter bishul | PASS |
| T5c | of+almond-milk (rema) → NO maras-ayin warning (only beheima triggers) | PASS |
| T6 | chagav+chalav (mechaber) → heter bishul | PASS |
| T7 | tamei+tahor (bach world) → issur d'rabbanan BB (chumra layer) | PASS |

Build pipeline: `python -m mistaber.dsl.build` → 29 files compiled, 280 predicates registered, no warnings.

## Open Items for Phase 3 (Validate)

- Author `.hll` scenario files and `test_yd_87_3.py` in `.mistaber-artifacts/tests/`
- Verify no interference with pre-existing YD 87 and YD 89 tests (`pytest tests/integration/`)
- Test `machloket/4` queries expose the Shach-vs-Bach dispute correctly
- Verify `explain(atom, world='rema')` produces readable derivation traces for the almond-milk rules

## Artifacts

- `.mistaber-artifacts/encoding-report-YD-87-3.md` (this file)
- `.mistaber-artifacts/encoding-mapping-YD-87-3.yaml`

HLL source artifacts (part of repo):
- `mistaber/dsl/corpus/yd_87/seif_3.hll`
- `mistaber/dsl/worlds/mechaber.hll` (modified)
- `mistaber/dsl/worlds/rema.hll` (modified)
- `mistaber/dsl/interpretations/bach.hll`
- `mistaber/dsl/schema/sorts.hll` (modified)
