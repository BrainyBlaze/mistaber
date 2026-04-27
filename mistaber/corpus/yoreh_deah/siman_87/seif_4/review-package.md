---
phase: review
siman: 87
seif: 4
topic: Chalav Isha and Tamei Mixtures — Mara'it Ayin
timestamp: 2026-04-23T10:30:00Z
---

# Review Package — YD 87:4

## Encoding Summary

**6 rules encoded** across 4 rule blocks (seif_4.hll) + 2 interpretation blocks (shach.hll, taz.hll).  
**Worlds involved:** base, mechaber, rema, peri_toar (new), levush (new), ashk_ah (extended), shach, taz.  
**Tests:** 18/18 passed. 720/720 regression tests passed.

---

## Encoding Decisions

### ED-87-4-001 — Event Identification (confidence: definitive)
**Choice:** Model YD 87:4 as two rule blocks in a single seif_4.hll: (A) Mechaber: chalav isha bishul issur d'rabanan via mara'it ayin; (B) Rema: a fortiori, chalav temei'ah/basar tamei similarly forbidden; poultry exempted.  
**Rationale:** Both clauses share the mara'it ayin mechanism and are cross-referenced in commentary.  
**HLL:** `@rule r_isha_bishul`, `r_isha_bitul`, `r_tamei_rema_beheima`, `r_of_rema_marit_exempt`

### ED-87-4-002 — Feature Selection (confidence: definitive)
**Choice:** Extend `food_category` enum with `chalav_isha`. Add `is_isha_chalav_mixture/1` helper predicate in base.hll.  
**Critical design:** `not food_type(F, chalav_isha)` guard in `mixture_has_chalav` prevents d'oraita misfiring (Chullin 113b).  
**HLL:** `dsl/schema/sorts.hll`, `dsl/corpus/yd_87/base.hll`

### ED-87-4-003 — Category Assignment (confidence: definitive)
**Choice:** d_rabanan + `issur_reason(R, marit_ayin)`. New `issur_reason_type` enum: `[marit_ayin, gzeirat_hakatuv, sakana_refuit]`.  
**Rationale:** Mara'it ayin is a reason, not a madrega level — drives bitul leniency and Taz machloket.  
**HLL:** `dsl/schema/sorts.hll`, `seif_4.hll`

### ED-87-4-004 — Boundary Case: Machloketim (confidence: probable)
**Choice:** Two machloketim encoded:  
(1) Taz vs Rema: chalav temei'ah — Rema asserts issur, Taz asserts heter (mara'it ayin inapplicable when ingredient inherently forbidden).  
(2) Shach vs Rema: of+chalav — Rema asserts heter, Shach asserts issur d'rabanan.  
**HLL:** `dsl/interpretations/taz.hll`, `dsl/interpretations/shach.hll`

### ED-87-4-005 — Boundary Case: Bitul Shiur Machloket (confidence: probable)
**Choice:** Levush + Aruch HaShulchan require rov (not 60×). Mechaber + Peri Toar: batel without shiur (mashehu).  
**World model:** `peri_toar` world inherits from `mechaber`, asserts mashehu explicitly. `levush` world (new) asserts rov. `ashk_ah` inherits from levush. Dispute: `dispute(levush, peri_toar, isha_chalav_bitul_shiur)`.  
**HLL:** `seif_4.hll`, `dsl/worlds/levush.hll`, `dsl/worlds/peri_toar.hll`, `dsl/worlds/ashk_ah.hll`

---

## Review Checklist Progress

| Item | Check | Status |
|------|-------|--------|
| 1 | ED-87-4-001 reviewed | ✅ approved |
| 2 | ED-87-4-002 reviewed | ✅ approved |
| 3 | ED-87-4-003 reviewed | ✅ approved |
| 4 | ED-87-4-004 reviewed | ✅ approved |
| 5 | ED-87-4-005 reviewed | ✅ approved |
| 6 | Source coverage verified | ✅ Ketubot 60a + SA 81:7 rejected as redundant |
| 7 | World model verified | ✅ machloket_internal_option(ashk_ah) added |

---

## Artifacts

- `seif_4.hll` — 6 rules across 4 rule blocks
- `dsl/schema/sorts.hll` — chalav_isha enum, issur_reason_type enum
- `dsl/corpus/yd_87/base.hll` — is_isha_chalav_mixture predicates
- `dsl/interpretations/taz.hll` — Taz on chalav temei'ah
- `dsl/interpretations/shach.hll` — Shach on of+chalav
- `dsl/worlds/levush.hll` — new world
- `dsl/worlds/peri_toar.hll` — new world
- `dsl/worlds/ashk_ah.hll` — extended parents
- `test_yd_87_4.py` — 18 tests, 18 passed
- `scenario_pos_87_4.hll`, `scenario_neg_87_4.hll`
