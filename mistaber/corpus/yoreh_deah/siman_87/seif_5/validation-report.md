# Validation Report — validate (Phase 3)
# SA Yoreh De'ah 87:5

**Session:** 4b335148-7916-4f1a-b292-98195ffe62a8  
**Phase:** validate  
**Validated:** 2026-04-26  
**Result:** passed: true

---

## 1. Scenario `.hll` files + `test_yd_87_5.py` exist and pass

**Status:** PASS

| File | Present |
|------|---------|
| `.mistaber-artifacts/tests/scenario_pos_87_5.hll` | ✓ |
| `.mistaber-artifacts/tests/scenario_neg_87_5.hll` | ✓ |
| `.mistaber-artifacts/tests/scenario_pos_87_5_alone.hll` | ✓ |
| `.mistaber-artifacts/tests/test_yd_87_5.py` | ✓ |

pytest result: **8/8 passed** (0.81s)

---

## 2. `engine_analyze` confirms claims

**Status:** PASS

### R1 — Complete egg (white+yolk) + dairy = mutar

Scenario facts: `is_beitza_of(beitza_g). egg_has_white(beitza_g). egg_has_yolk(beitza_g). is_embedded_beitza(beitza_g). food(cow_milk). food_type(cow_milk, chalav). mixture(m1). contains(m1, beitza_g). contains(m1, cow_milk).`  
World: mechaber

| Expected atom | Found |
|--------------|-------|
| `gmurah(beitza_g)` | ✓ |
| `is_gmurah_egg_mixture(m1)` | ✓ |
| `asserts(mechaber,heter(achiila,m1))` | ✓ |
| `issur(achiila,m1,...)` | ✗ absent (correct — no issur for gmurah) |

Note: `is_embedded_beitza(beitza_g)` asserted but does NOT block `gmurah` — confirms ED-87-5-004 (SA: «אע"פ שהיא מעורה»).

### R2 — Yolk-only egg + dairy = assur d'rabanan

Scenario facts: `is_beitza_of(beitza_y). egg_has_yolk(beitza_y). food(milk). food_type(milk, chalav). mixture(m3). contains(m3, beitza_y). contains(m3, milk).`  
World: mechaber

| Expected atom | Found |
|--------------|-------|
| `beitza_qualifies_as_basar(beitza_y)` | ✓ |
| `is_non_gmurah_egg_mixture(m3)` | ✓ |
| `asserts(mechaber,issur(achiila,m3,d_rabanan))` | ✓ |
| `asserts(mechaber,issur(achiila,m3,d_oraita))` | ✗ absent (correct) |

### R3 — Yolk-only egg eaten alone → dairy permitted

Scenario facts: `is_beitza_of(beitza_alone). egg_has_yolk(beitza_alone). eaten_beitza_alone(beitza_alone).`  
World: mechaber

| Expected atom | Found |
|--------------|-------|
| `beitza_qualifies_as_basar(beitza_alone)` | ✓ |
| `no_basar_waiting_restriction(beitza_alone)` | ✓ |
| `asserts(mechaber,heter(achiila,beitza_alone))` | ✓ |

---

## 3. `engine_machloket` — dispute check

**Status:** PASS (no unexpected disputes)

`mistaber machloket "asserts(W, X)"` → **No disputes found**

Expected: no disputes in base ontology without scenario facts. The seif_5 rules apply only when `is_beitza_of(E)` is asserted as scenario input. No world asserts conflicting claims about the new egg predicates.

---

## 4. New predicates registered in ontology

**Status:** PASS

`mistaber query "rule(R)"` confirms:
- `r_bb_seif5_gmurah_heter` ✓
- `r_bb_seif5_yolkonly_issur` ✓
- `r_bb_seif5_after_alone_heter` ✓

All three rules carry: `scope(id, mechaber)`, `makor(id, sa("yd:87:5"))`, `madrega(id, d_rabanan)` + xclingo trace annotations.

---

## 5. Full test suite

**Status:** PASS (pre-existing failures are not regressions)

```
725 passed, 3 failed in 167.39s
```

The 3 failures are in `tests/dsl/test_new_directives.py::TestEmitterNewDirectives`:
- `test_emit_endorsement`
- `test_emit_endorsement_with_when`  
- `test_emit_endorsement_unconditional`

**Confirmed pre-existing:** these same tests fail on the commit before seif_5.hll was added (`git stash` → same 3 failures). Root cause: M12 Phase 12B.0 constraint requiring `madrega=` kwarg on `@endorses` with `issur` predicate — unrelated to this encoding session.

---

## Compile Results

```
Build complete.
Found 33 .hll files + 1 .lp passthrough(s)
Registry: 45 sorts, 311 predicates, 96 enum values, 9 worlds, 2 interpretations
Compiled 33 files (0 errors)
Generated meta.lp
```

---

## Findings Summary

No blocking findings.

One informational note: the 3 pre-existing test failures in `test_new_directives.py` should be tracked separately (M13 complexity milestone per commit history). They are out of scope for this encoding session.

---

## Conclusion

**passed: true**

All validate DoD criteria satisfied:
- ✓ Scenario `.hll` files + `test_yd_87_5.py` exist and pass (8/8)
- ✓ `engine_analyze` confirms all 3 rules produce correct atoms
- ✓ `engine_machloket` — no unexpected disputes
- ✓ `compile_results` — clean build, 0 errors
- ✓ ≥4 session notes added

Ready for Phase 4 (review) upon human approval.
