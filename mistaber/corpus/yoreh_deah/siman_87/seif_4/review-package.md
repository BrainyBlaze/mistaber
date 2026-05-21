# Review Package: SA YD 87:4 — Chalav Isha and Tamei Mixtures: Mara'it Ayin

**Session:** yd_87-4  
**Date:** 2026-05-20  
**Phase:** review  
**Reviewer:** RNekhoda

---

## Component 1: Executive Summary

**Reference:** Yoreh Deah 87:4  
**Topic:** Cooking meat with chalav isha — d'rabanan prohibition based on mara'it ayin; Rema's kal vachomer to chalav temei'ah/basar tamei; bitul without shiur; machloketim with Taz/Shach/Levush.

### Encoding Metrics

| Metric | Value |
|--------|-------|
| Rule blocks | 6 (r_isha_bishul, r_isha_bitul, r_isha_bitul_peri_toar, r_isha_bitul_levush, r_tamei_rema_beheima, r_of_rema_marit_exempt) |
| Worlds | mechaber, rema, peri_toar, levush + shach/taz via interpretations |
| Machloket count | 3 |
| Encoding decisions | 5 (3 definitive, 2 probable) |

### Checkpoint Status

- Corpus Preparation: ✅ Approved (RNekhoda)
- HLL Encoding: ✅ Approved (RNekhoda)
- Validation: ✅ Approved — 20/20 pytest, 13/13 QA, 38 HLL files SAT

---

## Component 2: Source Verification

### Original Hebrew Text

**Mechaber (SA YD 87:4):**
> אסור לבשל בחלב אשה מפני מראית העין ואם נפל לתוך התבשיל בטל ואין צריך שיעור

**Translation:** Forbidden to cook meat in a woman's milk, due to mara'it ayin (d'rabanan). If it fell into food — batel without shiur.

**Rema gloss:**
> ונראה לפי זה דכל שכן דאסור לבשל לכתחלה בחלב טמאה או בשר טמא בחלב טהור ודוקא בשר בהמה אבל בעוף דרבנן אין לחוש

**Translation:** A fortiori: forbidden to cook with chalav temei'ah or basar tamei + kosher milk — specifically beheima; for of (poultry, d'rabanan), no concern.

### Talmudic Basis

**Chullin 113b:** Three repetitions of "lo tevashel gedi" exclude chalav temei'ah and chalav isha from the d'oraita prohibition. Both are at most d'rabanan. SA YD 87:4 rests entirely on mara'it ayin.

### Derivation Chain

```mermaid
flowchart TD
    Torah["Torah: Shemot 23:19 / 34:26 / Devarim 14:21\nLo tevashel gedi bachalev imo × 3"]
    Chullin["Chullin 113b: excludes chalav tamei + chalav isha from d'oraita"]
    Torah --> Chullin
    Rambam["Rambam Ma'achalot Asurot 9:3-5:\nchalav isha mutar once separated"]
    Chullin --> Rambam
    Tur["Tur YD 87 + Rashba: mara'it ayin applies to chalav isha"]
    Rambam --> Tur
    SA["SA YD 87:4 Mechaber:\nchalav isha assur d'rabanan (mara'it ayin); batel without shiur"]
    Tur --> SA
    Rema["Rema: kal vachomer — chalav temei'ah + basar tamei assur\nScope: beheima only"]
    SA --> Rema
    Taz["Taz 87:5: disputes kal vachomer\nNo mara'it ayin when ingredient inherently non-kosher"]
    Shach7["Shach 87:7: agrees Taz logic; leniency with medical need"]
    Shach8["Shach 87:8: disputes Rema of/beheima limit (SA 100:6, Rashba)"]
    Rema --> Taz
    Rema --> Shach7
    Rema --> Shach8
    PeriToar["Peri Toar: bitul without any shiur — supports Mechaber"]
    AhS["Levush + Aruch HaShulchan: requires rov (not 60×)"]
    KH["Kaf HaChayim 87:29-30: summarizes bitul machloket"]
    SA --> PeriToar
    SA --> AhS
    PeriToar --> KH
    AhS --> KH
```

### Commentary Excerpts

**Taz (YD 87:5):** Mara'it ayin applies only when each ingredient is individually kosher. Non-kosher ingredient → no observer assumes standard BB violation. Also: AZ 35b — chalav tamei is visually distinct.

**Shach (YD 87:7):** Agrees Taz logic; one cannot be lenient against Rema without genuine need.

**Shach (YD 87:8):** Disputes Rema's of/beheima limit — per SA 100:6 and Rashba, no distinction.

**Kaf HaChayim (87:29-30):** Peri Toar = mashehu; Levush/AhS = rov (not 60×).

---

## Component 3: Encoding Review

### Rule Blocks

| Rule ID | World | Trigger | Asserts | Madrega |
|---------|-------|---------|---------|---------|
| r_isha_bishul | mechaber | `is_isha_chalav_mixture(M)` | `issur(bishul, M, d_rabanan)` | d_rabanan |
| r_isha_bitul | mechaber | `is_isha_chalav_mixture(M)` | `bitul(M, mashehu)` | d_rabanan |
| r_isha_bitul_peri_toar | peri_toar | `is_isha_chalav_mixture(M)` | `bitul(M, mashehu)` | d_rabanan |
| r_isha_bitul_levush | levush | `is_isha_chalav_mixture(M)` | `bitul(M, rov)` | d_rabanan |
| r_tamei_rema_beheima | rema | `is_tamei_tahor_cross_mixture(M)` + `mixture_has_basar(M, beheima)` | `issur(bishul, M, d_rabanan)` | d_rabanan |
| r_of_rema_marit_exempt | rema | `is_of_chalav_mixture(M)` | `rema_of_exempt_seif4(M)` (scope annotation) | d_rabanan |

### Machloket Details

| ID | World A | Position A | World B | Position B |
|----|---------|-----------|---------|-----------|
| chalav_temei_marit_ayin | taz | heter bishul (no mara'it ayin) | rema | issur bishul d'rabanan |
| of_beheima_marit_ayin_scope | shach | `asserts(shach, issur(bishul, M, d_rabanan))` for of+tamei/tahor | rema | `rema_of_exempt_seif4(M)` — of excluded from seif 4 extension |
| isha_chalav_bitul_shiur | peri_toar | mashehu | levush | rov |

### Statement→Rule Traceability

| Source Statement | Rule ID | Encoded Predicate |
|-----------------|---------|-------------------|
| "אסור לבשל בחלב אשה" | r_isha_bishul | `issur(bishul, M, d_rabanan)` + `issur_reason(marit_ayin)` |
| "בטל ואין צריך שיעור" | r_isha_bitul | `bitul(M, mashehu)` + `rule_bitul_shiur(mashehu)` |
| Peri Toar endorses mashehu | r_isha_bitul_peri_toar | `bitul(M, mashehu)` independently |
| Levush: requires rov | r_isha_bitul_levush | `bitul(M, rov)` + `rule_bitul_shiur(rov)` |
| Rema: "כל שכן...בחלב טמאה" (beheima) | r_tamei_rema_beheima | `issur(bishul, M, d_rabanan)` on cross-mixture |
| Rema: "אבל בעוף...אין לחוש" | r_of_rema_marit_exempt | `rema_of_exempt_seif4(M)` — scope annotation (heter inherited from seif 3; Shach disputes via `r_shach_of_marit_ayin`) |

---

## Component 4: Validation Evidence

### Test Results

| Suite | Passed | Total |
|-------|--------|-------|
| pytest test_yd_87_4.py | 20 | 20 |
| QA engine scenarios | 13 | 13 |
| Full regression (pytest tests/) | 42 | 42 |
| HLL compilation | 38 files, 0 warnings | — |

### Key Atoms Verified

```
is_isha_chalav_mixture(M)                              ✓
asserts(mechaber, issur(bishul, M, d_rabanan))         ✓  (chalav isha)
issur_reason(r_isha_bishul, marit_ayin)                ✓
asserts(mechaber, bitul(M, mashehu))                   ✓
rule_bitul_shiur(r_isha_bitul, mashehu)                ✓
rule_bitul_shiur(r_isha_bitul_levush, rov)             ✓
dispute(levush, peri_toar, isha_chalav_bitul_shiur)    ✓
dispute(shach, rema, of_beheima_marit_ayin_scope)      ✓
dispute(taz, rema, chalav_temei_marit_ayin)            ✓
asserts(rema, issur(bishul, M, d_rabanan))             ✓  (tamei + beheima)
asserts(mechaber, heter(bishul, M))                    ✓  (tamei — Mechaber disagrees)
NOT: asserts(_, issur(bishul, M, d_oraita))            ✓  (Chullin 113b exclusion)
```

### Engine Design Note

`asserts(W, bitul(M, Shiur))` = "W's required threshold for this mixture".  
NOT "mixture is batel". Ratio application is at the interpretation layer — documented in scenario_q011/q012 DESIGN NOTEs.

---

## Component 5: Questions & Concerns

### Known Limitations

| Item | Severity |
|------|----------|
| Engine has no ratio predicates — bitul application is interpretation-layer only | Info (by design) |
| Rema/Shach/Taz silence on bitul shiur encoded as `annotation(..., silent_probably_follows_peri_toar)` | Low — probable inference, not explicit source |
| Levush cited via Kaf HaChayim only (not on Sefaria directly) | Low — documented in ED-87-4-005 |

### Open Questions

None — all corpus-prep questions resolved.

---

## Encoding Decisions Review

| ID | Type | Confidence | Reviewer Status |
|----|------|------------|-----------------|
| ED-87-4-001 | event_identification | definitive | ✅ Approved (RNekhoda) |
| ED-87-4-002 | feature_selection | definitive | ✅ Approved (RNekhoda) |
| ED-87-4-003 | category_assignment | definitive | ✅ Approved (RNekhoda) |
| ED-87-4-004 | boundary_case | probable | ✅ Approved (RNekhoda) |
| ED-87-4-005 | boundary_case | probable | ✅ Approved (RNekhoda) |

---

## Checklists

### Halachic Accuracy

| Item | Status |
|------|--------|
| Ruling Accuracy | ✅ Verified correct (RNekhoda) |
| Conditions Complete | ✅ Verified correct (RNekhoda) |
| Exceptions Encoded | ✅ Verified correct (RNekhoda) |
| Madrega Correct | ✅ Verified correct (RNekhoda) |
| Machloket Positions | ✅ Verified correct (RNekhoda) |
| Makor Chain | ✅ Verified correct (RNekhoda) |
| Practical Alignment | ✅ Verified correct (RNekhoda) |

### Technical Accuracy

| Item | Status |
|------|--------|
| Predicates per registry | ✅ Verified correct (RNekhoda) |
| @declare/@sort/@enum directives | ✅ Verified correct (RNekhoda) |
| @encoding_note present | ✅ Verified correct (RNekhoda) |
| Build clean | ✅ Verified correct (RNekhoda) |
| DSL source matches archive path | ✅ Verified correct (RNekhoda) |
