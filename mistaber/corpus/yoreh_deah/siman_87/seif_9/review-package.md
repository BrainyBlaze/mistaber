# Review Package: SA Yoreh De'ah 87:9 — Chalav Keivah (Milk Found in the Abomasum)

**Reviewed by:** RNekhoda  
**Date:** 2026-06-05  
**Session:** yd_87-9  

---

## 1. Executive Summary

| Metric | Value |
|--------|-------|
| Reference | SA YD 87:9 |
| Topic | חלב הנמצא בקיבה — milk found in abomasum |
| Rules Encoded | **7** (3 Mechaber heter + 1 Rema karush heter + 3 Rema tzalul issur) |
| Worlds Covered | mechaber, rema |
| Machloket Count | 2 (primary: mechaber↔rema on tzalul; secondary: rabbenu_tam↔rashi on karush) |
| Complexity Score | 6/10 |
| Review Finding | **HAL-2**: issur(hanaah, d_oraita) for Rema/tzalul was missing — added at review |

### Checkpoint Status
- ✅ Corpus Preparation: Approved (16 sources, 4 encoding decisions)
- ✅ HLL Encoding: Approved (6 rules → 7 after review fix)
- ✅ Validation: Approved (22/22 tests, 11/11 QA verdicts pass)
- ✅ Review: In progress

### Key Decisions
1. ED-87-9-001: Event = mixture presence (not bishul act)
2. ED-87-9-002: Feature = karush/tzalul physical state (two subtypes)
3. ED-87-9-003: Category = isolated food_category (pirsha = outside chalav domain)
4. ED-87-9-004: Boundary = Mechaber+Rema active; Rashi/Maharshal as annotation

---

## 2. Source Verification

### Primary Text (SA YD 87:9)
**Hebrew:**
> חלב הנמצא בקיבה אינו חלב ומותר לבשל בו בשר אפילו בצלול שבה (טור בשם רי"ף ורמב"ם) ויש מי שאוסר (תוס' ורא"ש ור"ת ורשב"א ור"ן) (וכן נוהגין):

**English (Sefaria Community Translation):**
> Milk that was found in the stomach [of the animal] is not called milk, and it is permitted to cook meat in it, even in the liquidy part. And there are those that forbid it (Tosfos, Rosh, Rabbeinu Tam, Rashba and Ran) — and so is our custom.

### Derivation Chain
```
Torah: Shemot 23:19 (lo tevashel gedi b'chalev imo)
  ↓
Mishnah Chullin 8 (kol habasar — BB framework)
  ↓
Chullin 116b hilkheta: "חלב המכונס בה פירשא בעלמא" ← PRIMARY TALMUDIC SOURCE (lenient camp)
Chullin 116a Mishna: קֵבַת גּוֹי וְשֶׁל נְבֵלָה אֲסוּרָה (keivah context)
  ├── Rashi on Chullin 116a: קבה = חלב קרוש שבתוך הקבה → karush = chalav mamash (stringent)
  └── Tosafot on Chullin 116a: keivah-as-rennet = d'rabanan (Torah forbids only derech bishul)
Chullin 109b:9 (baraita: keivah bishulah b'chalavah — stringent camp basis)
  ↓
Rif Chullin 38b:2 → mutar (pirsha)
Rambam MT Maachalot Asurot 9:15 → pirsha, mutar
  ↓
Tur YD 87 → documents 3-way machloket (Rif/Rambam vs Rabbenu Tam vs Rashi)
  ↓
Beit Yosef YD 87 → rules like Rif
  ↓
SA YD 87:9 (Mechaber=Rif; Rema gloss=Rabbenu Tam "vechen nohagim")
  ↓
Shach sk24: yatza mi-torat ochel (pirsha rationale)
Shach sk25: tzalul=assur bedieved; tzalul-she-nikrash=din tzalul; Maharshal=Rashi (minority)
Taz sk7: Rema explicitly ruled like Rabbenu Tam
Arukh HaShulchan YD 87:35: chalav shechuta supports Rif; Rabbenu Tam=chalav mamash
Arukh HaShulchan YD 87:38: SA follows Rif; Rashi not even cited by SA; seif 10 conditions
Kaf HaChayim 87:74-75: pirsha rationale (sk74); even Sefardim machmir for tzalul (sk75)
```

### Commentary Summary

| Commentary | Position | Classification |
|---|---|---|
| Rashi on Chullin 116a | קבה = חלב קרוש שבתוך הקבה — karush IS chalav mamash (stringent view) | DISPUTE (basis for Rashi/Maharshal position) |
| Tosafot on Chullin 116a | Keivah-as-rennet = d'rabanan (Torah prohibits only derech bishul, not curdling) | QUALIFICATION (relevant for seif 10 rennet use) |
| Shach sk24 | Pirsha — yatza mi-torat ochel, chashiv k'parsha v'tinovet | CLARIFICATION (Mechaber rationale) |
| Shach sk25 | Tzalul=assur bedieved; tzalul-she-nikrash=din tzalul; Maharshal=Rashi (minority, not adopted) | QUALIFICATION |
| Taz sk7 | Rema = Rabbenu Tam explicitly (karush mutar, tzalul assur) | CLARIFICATION |
| AH 87:35 | Chalav shechuta argument supports Rif (mutar mid'rabanan); Rabbenu Tam holds tzalul = chalav mamash | CLARIFICATION |
| AH 87:38 | SA follows Rif; Rashi's view not even cited by SA; seif 10 adds salting/soaking conditions | PRACTICAL |
| Kaf HaChayim sk75 | Even Sefardim should be machmir for tzalul bedieved (kiwan sherebu haosrim) | PRACTICAL |

---

## 3. Encoding Review

### Rules (7 total)

```prolog
% MECHABER (Rif/Rambam): chalav_keivah = pirsha — heter for all
@rule(r_keivah_mechaber_heter_bishul)  → asserts(mechaber, heter(bishul, M))
@rule(r_keivah_mechaber_heter_achiila) → asserts(mechaber, heter(achiila, M))
@rule(r_keivah_mechaber_heter_hanaah)  → asserts(mechaber, heter(hanaah, M))
  condition: is_chalav_keivah_mixture(M) [all states: karush + tzalul + unspecified]
  makor: SA 87:9, Tur 87, Rif Chullin 38b, Rambam MT 9:15, Chullin 116b

% REMA (Rabbenu Tam): karush = pirsha (heter)
@rule(r_rema_keivah_karush_heter)      → asserts(rema, heter(bishul/achiila/hanaah, M))
  condition: is_chalav_keivah_karush_mixture(M)
  makor: SA 87:9 Rema, Taz sk7, Shach sk25, Tur 87

% REMA (Rabbenu Tam): tzalul = chalav mamash (issur d'oraita)
@rule(r_rema_keivah_tzalul_issur_bishul)  → asserts(rema, issur(bishul, M, d_oraita))
@rule(r_rema_keivah_tzalul_issur_achiila) → asserts(rema, issur(achiila, M, d_oraita))
@rule(r_rema_keivah_tzalul_issur_hanaah)  → asserts(rema, issur(hanaah, M, d_oraita))  ← ADDED HAL-2
  condition: is_chalav_keivah_tzalul_mixture(M)
  madrega: d_oraita
  makor: SA 87:9, Taz sk7, Shach sk25, AH 87:35, Chullin 116a/109b
```

### Statement→Rule Traceability

| Statement | Rule | World |
|---|---|---|
| s1: אינו חלב (not milk — pirsha) | r_keivah_mechaber_heter_* | mechaber |
| s2: מותר לבשל בו בשר (mutar bishul) | r_keivah_mechaber_heter_bishul | mechaber |
| s3: ויש מי שאוסר (tzalul assur) | r_rema_keivah_tzalul_issur_* | rema |
| s4: וכן נוהגין (minhag=Rabbenu Tam) | r_rema_keivah_karush_heter + tzalul issur | rema |

### Annotation Layer
- `maharshal_ys_25_107_karush_assur_not_encoded_as_active_psak_in_corpus` — on r_rema_keivah_karush_heter
- `kaf_hachayim_sk75_kiwan_sherebu_haosrim_afilu_bekarosh_machmir_tzalul_afilu_sefardim` — on r_keivah_mechaber_heter_bishul
- `tzalul_she_nikrash_din_tzalul_rashba_shach_sk25` — on tzalul issur rules
- `ah_87_35_chalav_shechuta_supports_rif_not_reduces_rabbenu_tam` — on tzalul issur rules

---

## 4. Validation Evidence

| Category | Result |
|---|---|
| Build | ✅ 0 warnings, SAT |
| Main tests (22) | ✅ 22/22 in 3.86s |
| Tech health | ✅ 19/19 + 4/4 overlay |
| Path discipline | ✅ 1/1 |
| QA questions | ✅ 11/11 pass (all verdicts) |
| Smoke (analyze_hll) | ✅ PASSED |

### Key QA Results
- Q001: Mechaber + tzalul → heter (pirsha) ✅
- Q002: Rema + tzalul → issur(bishul/achiila, d_oraita) ✅
- Q003: Both + karush → heter ✅
- Q004: Tzalul-she-nikrash → din tzalul, issur preserved ✅
- Q009: Unknown state → Rema emits no assertion (state must be specified) ✅
- Q010/Q011: Shach l'chatchila/bedieved: heter via active rule; Shach in annotation ✅

### Derivation Traces

**Claim 1: Mechaber world → heter(bishul, M) for chalav_keivah mixture**

```
engine.explain("asserts(mechaber,heter(bishul,m1))", world="mechaber",
    additional_facts="food(beef). food_type(beef,beheima). food(tz). food_type(tz,chalav_keivah_tzalul). mixture(m1). contains(m1,beef). contains(m1,tz).")

Derivation:
  asserts(mechaber, heter(bishul, m1))
    ← r_keivah_mechaber_heter_bishul
    ← is_chalav_keivah_mixture(m1)
      ← mixture_has_chalav_keivah(m1)
        ← mixture(m1), contains(m1, tz), food(tz), food_type(tz, chalav_keivah_tzalul)
          [chalav_keivah_tzalul subcategory chalav_keivah → triggers mixture_has_chalav_keivah]
      ← mixture_has_basar(m1, beheima)
        ← mixture(m1), contains(m1, beef), food(beef), food_type(beef, beheima)
Source: makor(r_keivah_mechaber_heter_bishul, sa("yd:87:9"))
        makor(r_keivah_mechaber_heter_bishul, rambam("maachalot_asurot:9:15"))
```

**Claim 2: Rema world → issur(bishul, M, d_oraita) for chalav_keivah_tzalul mixture**

```
engine.explain("asserts(rema,issur(bishul,m1,d_oraita))", world="rema",
    additional_facts="food(beef). food_type(beef,beheima). food(tz). food_type(tz,chalav_keivah_tzalul). mixture(m1). contains(m1,beef). contains(m1,tz).")

Derivation:
  asserts(rema, issur(bishul, m1, d_oraita))
    ← r_rema_keivah_tzalul_issur_bishul
    ← is_chalav_keivah_tzalul_mixture(m1)
      ← mixture_has_chalav_keivah(m1) [with food_type tzalul]
        ← food_type(tz, chalav_keivah_tzalul) ∧ NOT guarded by mixture_has_chalav
      ← mixture_has_basar(m1, beheima)
        ← food_type(beef, beheima)
Source: makor(r_rema_keivah_tzalul_issur_bishul, sa("yd:87:9"))
        makor(r_rema_keivah_tzalul_issur_bishul, chullin("116a"))
        madrega: d_oraita (Rabbenu Tam: tzalul = chalav mamash, Torah-level prohibition)
```

**Claim 3 (HAL-2): Rema world → issur(hanaah, M, d_oraita) for tzalul**

```
Derivation: same chain as Claim 2 via r_rema_keivah_tzalul_issur_hanaah.
All three prohibitions (bishul/achiila/hanaah) follow from Rabbenu Tam's
classification of tzalul as chalav mamash — the three Torah prohibitions are
inseparable once the substance is classified as halachic chalav with beheima.
Source: AH 87:35 (a contrario: if it were chalav shechuta, Rabbenu Tam would agree with Rif)
```

---

## 5. Open Issues and Notes

### Resolved at Review
- **HAL-2 (Critical):** issur(hanaah, d_oraita) missing for Rema/tzalul — added rule `r_rema_keivah_tzalul_issur_hanaah`

### Pre-Commit Requirements (flagged by reviewer)
- [ ] Verify corpus-manifest.yaml updated with YD:87:9 entry
- [ ] Verify all archived files include the issur(hanaah) rule
- [ ] Verify encoding-decisions.yaml hll_refs updated with new rule
- [ ] Double-check seif_10.hll dependency (salting/soaking) noted but not yet encoded

### GitHub Issue
- [#259](https://github.com/BrainyBlaze/mistaber/issues/259) — engine.analyze_hll() performance (45s/call → 96s test suite)

---

## Encoding Decisions Review

| ID | Type | Choice | Confidence | Status |
|---|---|---|---|---|
| ED-87-9-001 | event_identification | is_chalav_keivah_mixture detection | definitive | ✅ Approved |
| ED-87-9-002 | feature_selection | Two subtypes: karush + tzalul | definitive | ✅ Approved |
| ED-87-9-003 | category_assignment | Isolated food_category (pirsha) | definitive | ✅ Approved |
| ED-87-9-004 | boundary_case | Mechaber+Rema active; Rashi/Maharshal annotation | definitive | ✅ Approved |

**Debatable decisions:** 0  
**Revision required:** 0 (HAL-2 fix applied at review)

---

## Checklist Summary

### Halachic Accuracy
- [x] HAL-1: Mechaber ruling accurate (pirsha, heter all aspects)
- [x] HAL-2: Rema/tzalul madrega d'oraita — **corrected to include hanaah**
- [x] HAL-3: Machloket positions + dispute() structural facts
- [x] HAL-4: Annotations (tzalul-she-nikrash, Kaf HaChayim, Shach) correct

### Technical Accuracy
- [x] TECH-1: Predicates, @declare, @enum, guard — 0 build warnings
- [x] TECH-2: 7 rules, all @makor, issur @madrega, heter no @madrega
- [x] TECH-3: @encoding_note with ED-NNN refs, dispute() facts
- [x] TECH-4: Commit path ready; corpus-manifest update flagged

### Encoding Decisions: 4/4 approved
