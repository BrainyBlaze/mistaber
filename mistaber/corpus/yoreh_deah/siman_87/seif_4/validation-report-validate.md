---
phase: validate
siman: 87
seif: 4
passed: true
timestamp: 2026-04-23T10:00:00Z
---

# Validation Report — validate — YD 87:4

## Result: PASSED (8/8)

### Checklist

| # | Check | Status | Detail |
|---|-------|--------|--------|
| 1 | Scenario .hll files exist | ✅ PASS | `scenario_pos_87_4.hll`, `scenario_neg_87_4.hll` |
| 2 | `test_yd_87_4.py` exists and passes | ✅ PASS | 18/18 tests passed |
| 3 | `engine_analyze` confirms issur claims | ✅ PASS | `asserts(mechaber, issur(bishul, m_isha, d_rabanan))` confirmed |
| 4 | `engine_machloket` confirms disputes | ✅ PASS | `dispute(levush, peri_toar, isha_chalav_bitul_shiur)` confirmed |
| 5 | Bitul machloket verified across worlds | ✅ PASS | mashehu: mechaber/peri_toar; rov: levush/ashk_ah; no conflicts |
| 6 | d'oraita exemption enforced | ✅ PASS | `is_beheima_chalav_mixture` does NOT fire for chalav_isha (Chullin 113b) |
| 7 | ≥4 notes logged | ✅ PASS | 4 notes logged |
| 8 | Full regression suite | ✅ PASS | 720/720 regression tests passed — no regressions |

### Test Summary

**`test_yd_87_4.py` — 18 tests, 18 passed (1.30s)**

| Class | Tests | Result |
|-------|-------|--------|
| `TestMixtureDetection` | 3 | ✅ |
| `TestMecharberIsurBishul` | 3 | ✅ |
| `TestBitulMachloket` | 6 | ✅ |
| `TestRemaOfExemption` | 2 | ✅ |
| `TestTazTameiHeter` | 2 | ✅ |
| `TestWorldInheritance` | 2 | ✅ |

### Engine Claims Verified

| Claim | World | Atom | Verified |
|-------|-------|------|---------|
| Chalav isha issur | mechaber | `asserts(mechaber, issur(bishul, m_isha, d_rabanan))` | ✅ |
| Bitul mashehu | mechaber | `holds(bitul(m_isha, mashehu), mechaber)` | ✅ |
| Bitul mashehu | peri_toar | `holds(bitul(m_isha, mashehu), peri_toar)` | ✅ |
| Bitul rov | levush | `holds(bitul(m_isha, rov), levush)` | ✅ |
| Bitul rov via inheritance | ashk_ah | `holds_via(inherited(levush), bitul(m_isha, rov), ashk_ah)` | ✅ |
| No d'oraita for chalav_isha | all | `holds(issur(bishul, m_isha, d_oraita), W)` = False | ✅ |
| Rema heter for of+chalav | rema | `asserts(rema, heter(bishul, m_of))` | ✅ |
| Rema issur tamei+beheima | rema | `asserts(rema, issur(bishul, m_tamei, d_rabanan))` | ✅ |

### Derivation Traces (xclingo)

Key derivation for `asserts(mechaber, issur(bishul, m_isha_beef, d_rabanan))`:
```
r_isha_bishul: asserts derived
  ← is_isha_chalav_mixture(m_isha_beef)
    ← mixture_has_chalav_isha(m_isha_beef)
      ← contains(m_isha_beef, human_milk), food_type(human_milk, chalav_isha)
    ← mixture_has_basar(m_isha_beef, beheima)
      ← contains(m_isha_beef, beef_steak), food_type(beef_steak, beheima)
```

Key derivation for `holds_via(inherited(levush), bitul(m_isha_beef, rov), ashk_ah)`:
```
kripke_rules: holds_via(inherited)
  ← accessible(ashk_ah, levush)
  ← holds(bitul(m_isha_beef, rov), levush)
    ← r_isha_bitul_levush: asserts derived
      ← is_isha_chalav_mixture(m_isha_beef)
  ← not overridden(bitul(m_isha_beef, rov), ashk_ah)
  ← not asserts(ashk_ah, bitul(m_isha_beef, rov))
```

### Findings Summary

No failures. All 8 checks pass. 18 targeted tests + 720 regression tests all pass.
