# Review Package — SA Yoreh De'ah 87:5
# Phase 4: Human Review

**Session:** 4b335148-7916-4f1a-b292-98195ffe62a8  
**Reviewer:** user  
**Date:** 2026-04-26  
**Result:** APPROVED (7/7 checklist items)

---

## Encoding Summary

**Source:** Shulchan Arukh, Yoreh De'ah 87:5  
**Topic:** Eggs found inside slaughtered poultry — status with dairy  
**World:** mechaber  
**Complexity:** 4/10

### Three Encoded Rules

| Rule ID | SA Clause | Ruling | Madrega |
|---------|-----------|--------|---------|
| `r_bb_seif5_gmurah_heter` | Clause 1 — complete egg (white+yolk) + dairy | MUTAR, even if embedded | d_rabanan |
| `r_bb_seif5_yolkonly_issur` | Clause 2 — yolk-only egg + dairy | ASSUR (achiila) | d_rabanan |
| `r_bb_seif5_after_alone_heter` | Clause 3 — yolk-only eaten alone → dairy after | MUTAR | d_rabanan |

---

## Checklist Review (7/7 — all approved)

### ✓ 1. Text fidelity
All three rules of SA YD 87:5 faithfully encoded:
- R1: `asserts(mechaber, heter(achiila, M)) :- is_gmurah_egg_mixture(M)` — complete egg with dairy is mutar, embedding irrelevant
- R2: `asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_yolk_only_egg_mixture(M)` — yolk-only + dairy forbidden
- R3: `asserts(mechaber, heter(achiila, E)) :- no_basar_waiting_restriction(E)` — dairy permitted after egg eaten alone

### ✓ 2. ED-87-5-001 — Event identification
Forbidden event = **achiila** (eating), not bishul.  
Shach (87:11): «לבשלם בחלב» means eating after cooking, not a prohibition on cooking itself. SA 86:3 confirms bishul alone is permitted even for actual poultry flesh. `issur(achiila,...)` correctly captures the legal event.

### ✓ 3. ED-87-5-002 — Feature selection
Three input features: `egg_has_white(E)`, `egg_has_yolk(E)`, `eaten_beitza_alone(E)`.  
`is_embedded_beitza(E)` declared but does NOT enter the gmurah rule — reflects SA's explicit «אע"פ שהיא מעורה».  
Qualifier-predicate `beitza_qualifies_as_basar(E)` used without altering `food_category` — Variant C confirmed correct.

### ✓ 4. ED-87-5-003 — Category assignment
`issur(achiila, M, d_rabanan)` — correct madrega.  
Poultry+milk is always d_rabanan (SA YD 87:3). The egg receives the qualifier `beitza_qualifies_as_basar` but is not actual basar. No source elevates egg+milk to d_oraita. d_oraita applies only to beheima+milk.

### ✓ 5. ED-87-5-004 — Boundary cases
`gmurah(E) :- is_beitza_of(E), egg_has_white(E), egg_has_yolk(E)` — Rashba definition, both components required.  
SA explicitly rejects Rashi (yolk alone sufficient). Aruch HaShulchan 87:19 confirms. Embedding does not affect gmurah status for basar-bechalav purposes.

### ✓ 6. Test coverage
8/8 tests passed, covering:
- R1: gmurah+dairy = heter; embedded still heter; gmurah ≠ qualifier
- R2: yolk-only+dairy = issur d_rabanan; not d_oraita
- R3: eaten alone → heter; no eaten_alone → no restriction
- Boundary: undeveloped egg (no yolk) also receives qualifier

### ✓ 7. HLL structure
- `@world(mechaber)` — correct scope for all rule blocks
- 4 `@encoding_note` directives with direct ED-87-5-001..004 references
- All 10 new predicates declared with `@declare` (hebrew + english + cwa/derived)
- Rule IDs: `r_bb_seif5_gmurah_heter`, `r_bb_seif5_yolkonly_issur`, `r_bb_seif5_after_alone_heter`
- Each `@rule` block has `@makor` + `@madrega`
- Build: 0 errors; xclingo trace annotations auto-generated

---

## Artifacts

| File | Status |
|------|--------|
| `mistaber/dsl/corpus/yd_87/seif_5.hll` | ✓ DSL source |
| `mistaber/ontology/corpus/yd_87/seif_5.lp` | ✓ Compiled |
| `.mistaber-artifacts/corpus-report-YD-87-5.md` | ✓ |
| `.mistaber-artifacts/corpus-sources-YD-87-5.yaml` | ✓ |
| `.mistaber-artifacts/corpus-chain-YD-87-5.mermaid` | ✓ |
| `.mistaber-artifacts/encoding-decisions-YD-87-5.yaml` | ✓ |
| `.mistaber-artifacts/validation-report-corpus-prep.md` | ✓ passed |
| `.mistaber-artifacts/validation-report-validate.md` | ✓ passed |
| `.mistaber-artifacts/tests/scenario_pos_87_5.hll` | ✓ |
| `.mistaber-artifacts/tests/scenario_neg_87_5.hll` | ✓ |
| `.mistaber-artifacts/tests/scenario_pos_87_5_alone.hll` | ✓ |
| `.mistaber-artifacts/tests/test_yd_87_5.py` | ✓ 8/8 passed |

---

## Final Decision

**APPROVED for commit.**  
All 4 encoding decisions reviewed and approved. All 7 checklist items passed. Ready for Phase 5 (commit).
