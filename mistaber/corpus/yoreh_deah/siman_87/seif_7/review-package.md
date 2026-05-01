# Review Package — YD 87:7
**Session:** yd_87-7 | **Date:** 2026-05-01 | **Phase:** review

---

## Component 1: Executive Summary

**Reference:** Yoreh Deah 87:7  
**Topic:** Shlil (Fetal Tissue) and Exempt Animal Parts in Basar BeChalav

### Encoding Metrics
| Metric | Value |
|--------|-------|
| Rules Encoded | 20 (mechaber: 7, rema: 7, ashk_ah: 6) |
| Worlds Covered | mechaber, rema, ashk_ah (sefardi_yo, ashk_mb inherit) |
| Machloket Count | 2 (ben pekua d'oraita status; hollow bone marrow safek) |
| New Predicates | 16 (is_shlil, is_basar_for_bb, is_non_basar_part, is_special_skin, is_moach, usually_has_marrow, is_hollow_bone, mixture_has_non_basar_part, is_non_basar_part_chalav_mixture, is_special_skin_chalav_mixture, is_hollow_bone_mixture, is_marrow_safek_doraita, food_part_type, bone_texture/2, mixture_has_soft_bone, requires_shishim_bitul) |
| New Sort Values | 14 (food_part_type enum: 12 values; bone_texture enum: kashim, rakhim) |
| New Food Category | non_basar_behema_part |
| Tests | 33 seif tests (25 positive/inheritance/machloket, 2 moach paths, 3 negative/boundary, 3 ED-87-7-006 shishim) |
| Complexity Score | 6/10 |

### Status
- Corpus Preparation: ✅ Approved
- HLL Encoding: ✅ Approved
- Validation: ✅ Approved (30/30 seif tests, 732/732 full suite)
- Review Phase (ED-87-7-006 additions): 33/33 seif tests, 765/765 full suite

### Key Decisions (ED-87-7-001…006)
1. **ED-001** — Shlil inherits beheima: `food_type(F, beheima) + is_shlil(F)` — no separate d'oraita rules needed
2. **ED-002** — `is_basar_for_bb(F)` binary: encodes Chullin 113b gedi inclusion/exclusion
3. **ED-003** — `non_basar_behema_part` new food category for exempt list → d'rabanan only
4. **ED-004a/b/c** — Three boundary cases: ben pekua (debatable), special skins (debatable), hollow bone marrow (probable)
5. **ED-005** — Moach (מוח) as explicit `food_part_type moach` → beheima → d'oraita (AH 87:29)
6. **ED-006** — Bone hardness + bitul: `bone_texture` (kashim/rakhim) → `requires_shishim_bitul` in ashk_ah (AH 87:29 "ken nire li"). Architecture fix: `is_hollow_bone` explicit marker required for hollow-bone reasoning (CWA).

---

## Component 2: Source Verification

### Original Hebrew Text (SA YD 87:7)

> **המבשל שליל בחלב חייב וכן האוכלו. אבל המבשל שליא או עור וגידים ועצמות ועיקרי קרנים וטלפים הרכים פטור וכן האוכלם פטור**

### English Translation
One who cooks a **שליל (fetus)** with milk is liable (חייב — d'oraita for both cooking and eating). One who cooks a **שליא (placenta), skin, sinews, bones, roots of horns, or soft hooves** is exempt (פטור — no d'oraita liability). *No Rema gloss.*

### Key Commentary Excerpts

#### Shach YD 87:22 (Siftei Kohen)
> «פטור וכן האוכלם כו'. ה"נ איסורא מיהא איכא»

*Patur from d'oraita — but issur d'rabanan remains (for both cooking and eating).*  
Classification: **authoritative amplification** — adds d'rabanan prohibition not explicit in SA.

#### Pri Megadim SD 87:22:1
> «כאן משמע דעצמות הקשים נמי אוסרין בב"ח מדרבנן»

*Hard bones are also forbidden d'rabanan for BB.*  
Classification: **clarification** — no distinction hard/soft for d'rabanan.

#### Pri Megadim SD 87:22:2
> «יש להסתפק באותן שעורותיהן כבשרן... ה"ה לענין בב"ח אפשר שאסור באכילה ובהנאה»

*We must question whether skins like basar (Rambam MA 4:21) are also d'oraita for BB.*  
Classification: **safek/tzarich iyun** — open question.

#### Arukh HaShulchan 87:28
> (Ben pekua — citing Nodeh BiYehuda Tinyana §36): ben pekua = d'oraita for BB; opposing view: like chalav shchuta.

#### Arukh HaShulchan 87:29
> «מוח שבעצמות הוה כבשר ממש» — marrow = basar mamash = d'oraita.  
> Hollow bone in dairy: if this bone type usually has marrow → safek d'oraita l'chumra.

### Derivation Chain (Source Chain)

```mermaid
graph TD
    TORAH["Torah: לא תבשל גדי בחלב אמו (×3)\n(Shemot 23:19, 34:26; Devarim 14:21)"]
    CHULIN["Chullin 113b — Shmuel\nגדי ×3: לרבות / להוציא"]
    RAMBAM_9["Rambam MA 9:7\nShlil = chayav; Shilya/or/... = patur"]
    RAMBAM_4["Rambam MA 4:21\nOr hashlil / or tachat ha'aliya /\nor beit haboshet = basar d'oraita"]
    SA["SA YD 87:7 (Mechaber)\nShlil = חייב; Exempt list = פטור\n[no Rema gloss]"]
    SHACH["Shach §22\nפטור — אבל איסורא מיהא איכא\n(d'rabanan for all exempt parts)"]
    PMG["Pri Megadim SD 87:22\n§1: Hard bones = d'rabanan\nHollow bone dispute M\"Y vs Bl\"Y\n§2: Special skins = safek d'oraita (צ\"ע)"]
    AH29["Arukh HaShulchan §29\nMarrow = basar d'oraita\nHollow bone: usually_has_marrow → safek\nSpecial skins: יש לדונם כבשר, צ\"ע"]
    AH28["Arukh HaShulchan §28\nBen pekua = d'oraita (AH)\nvs. patur (opposing view)"]

    TORAH --> CHULIN
    CHULIN --> RAMBAM_9
    RAMBAM_9 --> SA
    SA --> SHACH
    SHACH --> PMG
    RAMBAM_4 --> PMG
    RAMBAM_4 --> AH29
    SA --> AH28
    SA --> AH29
```

---

## Component 3: Encoding Review

### Helper Predicates (corpus/yd_87/seif_7.hll)

```prolog
% Shlil marker — covers ben_pekua too (both fetal tissue for BB)
is_shlil(F) :- food(F), food_part_type(F, shlil).
is_shlil(F) :- food(F), food_part_type(F, ben_pekua).

% Basar status for d'oraita BB (Chullin 113b gedi binary)
is_basar_for_bb(F) :- food(F), food_type(F, beheima).

% Exempt list marker
is_non_basar_part(F) :- food(F), food_type(F, non_basar_behema_part).

% Three special skins (Rambam MA 4:21)
is_special_skin(F) :- food(F), food_part_type(F, or_shlil).
is_special_skin(F) :- food(F), food_part_type(F, or_tachat_alya).
is_special_skin(F) :- food(F), food_part_type(F, or_beit_haboshet).

% Moach (ED-87-7-005): explicit marrow → beheima → d'oraita (no safek)
is_moach(F) :- food(F), food_part_type(F, moach).
food_type(F, beheima) :- is_moach(F).
is_basar_for_bb(F) :- is_moach(F).

% Hollow bone (ED-87-7-006 fix): requires explicit is_hollow_bone(B) marker — CWA
% Only עצם חלול (hollow bone) enters hollow-bone reasoning; solid bones do not
is_hollow_bone_mixture(M) :- mixture(M), contains(M,B), food(B), food_part_type(B, atzamot),
                              is_hollow_bone(B), mixture_has_chalav(M).
is_marrow_safek_doraita(M) :- is_hollow_bone_mixture(M), contains(M,B), food(B),
                               food_part_type(B,atzamot), usually_has_marrow(B).

% ED-87-7-006: bone_texture determines bitul threshold (AH 87:29)
mixture_has_soft_bone(M) :- mixture(M), contains(M,B), food(B),
                             food_part_type(B, atzamot), bone_texture(B, rakhim), mixture_has_chalav(M).
% requires_shishim_bitul asserted in ashk_ah world (rule: r_soft_bone_requires_shishim_ashk_ah)
```

### Mechaber World Rules (7 rules)

| Rule ID | Trigger | Ruling | Madrega | Makor |
|---------|---------|--------|---------|-------|
| *(inherited)* | is_beheima_chalav_mixture(M) | issur achiila/bishul/hanaah | d_oraita | SA 87:1, mechaber.hll |
| r_non_basar_part_issur_achiila | is_non_basar_part_chalav_mixture(M) | issur achiila | d_rabanan | SA 87:7, Shach §22 |
| r_non_basar_part_issur_bishul | is_non_basar_part_chalav_mixture(M) | issur bishul | d_rabanan | SA 87:7, Shach §22 |
| r_non_basar_part_heter_hanaah | is_non_basar_part_chalav_mixture(M) | heter hanaah | — | SA 87:1 |
| r_special_skin_issur_achiila | is_special_skin_chalav_mixture(M) | issur achiila | d_oraita (safek) | PMG SD 87:22:2, PT §15, AH §29 |
| r_special_skin_issur_hanaah | is_special_skin_chalav_mixture(M) | issur hanaah | d_oraita (safek) | PMG SD 87:22:2 |
| r_marrow_safek_issur_achiila | is_marrow_safek_doraita(M) | issur achiila | d_oraita (safek) | AH §29, PMG SD 87:22:1 |

### AshkAH World Rules (6 rules, additional to mechaber)

| Rule ID | Trigger | Ruling | Makor |
|---------|---------|--------|-------|
| r_ben_pekua_doraita_ashk_ah | is_shlil(F) + ben_pekua + chalav | issur achiila d_oraita | AH §28, NBY Tinyana §36 |
| r_non_basar_part_issur_achiila_ashk_ah | is_non_basar_part_chalav_mixture(M) | issur achiila d_rabanan | AH §29, Shach §22 |
| r_non_basar_part_issur_bishul_ashk_ah | is_non_basar_part_chalav_mixture(M) | issur bishul d_rabanan | AH §29 |
| r_special_skin_issur_achiila_ashk_ah | is_special_skin_chalav_mixture(M) | issur achiila d_oraita (safek) | AH §29 |
| r_marrow_safek_issur_achiila_ashk_ah | is_marrow_safek_doraita(M) | issur achiila d_oraita (safek) | AH §29, M"Y §16 |
| r_soft_bone_requires_shishim_ashk_ah | mixture_has_soft_bone(M) | requires_shishim_bitul (60× bedieved) | AH §29 ("ken nire li") |

### World Inheritance Diagram

```mermaid
graph TD
    BASE["base\n(shared facts)"] --> MECH["mechaber\nasserts d'rabanan for exempt list\nasserts safek d'oraita for special skins\nasserts safek d'oraita for hollow bone+marrow\n(shlil inherits from beheima rules)"]
    BASE --> REMA["rema\n(same rules as mechaber — no gloss on SA 87:7)"]
    MECH --> SEF["sefardi_yo\nholds_via(inherited(mechaber),...)"]
    REMA --> ASHK_MB["ashk_mb\nholds_via(inherited(rema),...)"]
    REMA --> LEVUSH["levush\nholds_via(inherited(rema),...)"]
    REMA --> ASHK_AH["ashk_ah\n+ ben_pekua d'oraita (AH §28)\ninherts from rema, gra, levush"]
```

### Statement → Rule Traceability

| SA Statement | Rule ID | Predicate | World |
|---|---|---|---|
| «המבשל שליל בחלב חייב» | *(mechaber.hll inherited)* | issur(bishul,M,d_oraita) | mechaber |
| «וכן האוכלו» | *(mechaber.hll inherited)* | issur(achiila,M,d_oraita) | mechaber |
| «המבשל שליא... פטור» | r_non_basar_part_issur_achiila (+Shach) | issur(achiila,M,d_rabanan) | mechaber |
| «וכן האוכלם פטור» | r_non_basar_part_heter_hanaah | heter(hanaah,M) | mechaber |
| Special skins safek (PMG/PT/AH) | r_special_skin_issur_achiila | issur(achiila,M,d_oraita)[safek] | mechaber |
| Hollow bone marrow safek (AH/M"Y) | r_marrow_safek_issur_achiila | issur(achiila,M,d_oraita)[safek] | mechaber |
| Ben pekua d'oraita (AH §28) | r_ben_pekua_doraita_ashk_ah | issur(achiila,M,d_oraita) | ashk_ah |
| Moach = basar mamash (AH §29) | ED-87-7-005 helper rules | food_type(F,beheima) via is_moach | corpus helper |

### Machloket Details

**Machloket 1 — Ben Pekua**
| Aspect | Arukh HaShulchan (ashk_ah) | Opposing View |
|---|---|---|
| Ruling | D'oraita for BB | Like chalav shchuta — patur |
| Basis | AH §28, NBY Tinyana §36 | Analogy to chalav shchuta |
| Encoded | r_ben_pekua_doraita_ashk_ah | annotation (not encoded as separate world) |

**Machloket 2 — Hollow Bone Marrow**
| Aspect | Minchat Yaakov §16, PMG (machmir) | Belei Yosef §99 (meikel) |
|---|---|---|
| Ruling | Safek d'oraita l'chumra | Lo machzikinun issura — mutar |
| Encoded | r_marrow_safek_issur_achiila (fires) | annotation(belei_yosef, r_marrow_safek_issur_achiila, meikel_lo_machzikinun_issura_bly_99_mutar) |

---

## Component 4: Validation Evidence

### Test Results

| Category | Passed | Failed | Total |
|---|---|---|---|
| Core shlil/exempt rules | 9 | 0 | 9 |
| Boundary cases (skins, bones, moach) | 6 | 0 | 6 |
| Classification helpers | 2 | 0 | 2 |
| B.3 Inheritance + Override | 4 | 0 | 4 |
| Endorse chain (holds_via) | 2 | 0 | 2 |
| C.5 Machloket | 4 | 0 | 4 |
| Moach (ED-87-7-005) — all worlds + negative | 3 | 0 | 3 |
| ED-87-7-006 — requires_shishim_bitul | 3 | 0 | 3 |
| **Regression** | **732** | **0** | **732** |
| **Total seif** | **33** | **0** | **33** |

### Sample Queries

#### Shlil + Chalav = D'oraita (mechaber)
```python
facts = "food(shlil_f). food_type(shlil_f, beheima). food_part_type(shlil_f, shlil). food(milk). food_type(milk, chalav). mixture(m1). contains(m1, shlil_f). contains(m1, milk)."
result = engine.analyze(facts, world="mechaber")
# → asserts(mechaber,issur(achiila,m1,d_oraita)) ✅
# → asserts(mechaber,issur(bishul,m1,d_oraita)) ✅
# → asserts(mechaber,issur(hanaah,m1,d_oraita)) ✅
# → holds_via(asserted,issur(achiila,m1,d_oraita),mechaber) ✅
```

#### Shilya + Chalav = D'rabanan Only
```python
facts = "food(shilya). food_type(shilya, non_basar_behema_part). food_part_type(shilya, shilya). ..."
# → asserts(mechaber,issur(achiila,m2,d_rabanan)) ✅
# → asserts(mechaber,heter(hanaah,m2)) ✅
# → NOT d'oraita ✅
```

#### Sefardi_yo Inherits via Kripke
```python
# → holds(issur(achiila,m_sy,d_oraita),sefardi_yo) ✅
# → holds_via(inherited(mechaber),issur(achiila,m_sy,d_oraita),sefardi_yo) ✅
```

#### Moach (ED-87-7-005) — Direct D'oraita
```python
facts = "food(moach_f). food_part_type(moach_f, moach). food(milk). food_type(milk, chalav). mixture(m_m). contains(m_m, moach_f). contains(m_m, milk)."
# → is_moach(moach_f) ✅
# → is_beheima_chalav_mixture(m_m) ✅ (moach → beheima path)
# → asserts(mechaber,issur(achiila,m_m,d_oraita)) ✅
# → NOT is_marrow_safek_doraita(m_m) ✅ (explicit moach ≠ safek path)
```

---

## Component 5: Questions & Concerns

### Open Questions from Corpus Preparation

#### Q1: Special Skins — Hanaah Status
**Question:** Does the safek d'oraita for hanaah apply when the skin itself is not explicitly eaten?  
**Context:** PMG says «אפשר שאסור... בהנאה» — uncertainty. AH says «יש לדונם כבשר, וצ"ע».  
**Resolution:** Encoded as safek d'oraita for hanaah. Annotation marks tzarich iyun.  
**Confidence:** Medium — follows majority posek assessment; unresolved.

#### Q2: Ben Pekua Opposing View Scope
**Question:** Does the opposing view (patur) apply only to ben pekua or also to regular shlil?  
**Context:** AH §28 mentions only ben pekua. Regular shlil is definitive d'oraita per SA.  
**Resolution:** Opposing view encoded only as annotation on r_ben_pekua_doraita_ashk_ah.  
**Confidence:** High — SA is clear on shlil; uncertainty only re: ben pekua.

#### Q3: Moach Path — When Safek vs. Direct
**Question:** If moach is visible in a bone (e.g., the chef can see it), is it "explicit moach" (direct d'oraita) or still "hollow bone safek"?  
**Context:** The distinction is practical: explicit moach entity vs. bone that usually has marrow.  
**Resolution:** ED-87-7-005 encodes as two separate input predicates — `food_part_type(F, moach)` for explicit; `usually_has_marrow(F)` for safek case. Decision left to user to assert correct fact.  
**Confidence:** Medium — the distinction is architecturally clear; practical identification is rabbinic.

### Agent Uncertainty Flags

| Issue | Severity | Notes |
|---|---|---|
| Special skins hanaah safek | Medium | All three poskim end tzarich iyun |
| Ben pekua machloket in ashk_ah | Low | Annotated; opposing view recorded |
| Moach explicit vs. safek boundary | Info | Two encoding paths cover both cases |

---

## Component 6: Encoding Decisions Review

| ID | Type | Question | Choice | Confidence | Status |
|---|---|---|---|---|---|
| ED-87-7-001 | event_identification | How to model shlil vs. beheima? | Inheritance: food_type beheima + is_shlil | definitive | ✅ approved |
| ED-87-7-002 | feature_selection | Binary feature for d'oraita/d'rabanan? | is_basar_for_bb(F) | definitive | ✅ approved |
| ED-87-7-003 | category_assignment | How to classify d'rabanan exempt list? | non_basar_behema_part food category | definitive | ✅ approved |
| ED-87-7-004a | boundary_case | Ben pekua = d'oraita? | AH world + machloket annotation | debatable | ✅ approved |
| ED-87-7-004b | boundary_case | Special skins = safek d'oraita? | is_special_skin + safek encoding | debatable | ✅ approved |
| ED-87-7-004c | boundary_case | Hollow bone marrow = safek d'oraita? | is_hollow_bone + usually_has_marrow → safek | probable | ✅ approved |
| ED-87-7-005 | feature_selection | Moach encoding path? | Variant A+ — food_part_type moach → beheima | definitive | ✅ approved |
| ED-87-7-006 | boundary_case | Bone hardness distinction for bitul? | bone_texture (kashim/rakhim) + requires_shishim_bitul; is_hollow_bone CWA gate | probable | ✅ approved |

### Session-Completion Readiness Preview

- [x] DSL source path: `mistaber/dsl/corpus/yd_87/seif_7.hll` — exists and matches validation artifacts
- [x] Archive path: `mistaber/corpus/yoreh_deah/siman_87/seif_7/` — reachable, will be populated in commit phase
- [x] corpus-manifest.yaml: planned to receive row `87:7` in commit phase — required for "truly complete"

---

---

## Component 7: Review Completion

**checklistProgress:** complete

### Halachic Checklist (8/8 approved)
- [x] Item 1: Ruling accuracy — approved
- [x] Item 2: Completeness — approved (ben_pekua makor verified → AH, not SA)
- [x] Item 3: Exceptions — approved (ED-87-7-006: bone classification, is_hollow_bone fix, tests 31-33)
- [x] Item 4: Edge cases — approved (special skins, ben_pekua, moach paths)
- [x] Item 5: Non-encoded matters — approved (practical identification, shiur bitul, other poskim)
- [x] Item 6: Machloket accuracy — approved (annotation pattern for both machloket)
- [x] Item 7: Madrega levels — approved (all 7 categories verified)
- [x] Item 8: Kripke worlds — approved (mechaber 7, rema 7, ashk_ah 6, inheritance correct)

### Technical Checklist (11/11 approved)
- [x] T1: @declare for all 16 new predicates
- [x] T2: @sort for food_part_type + bone_texture
- [x] T3: @rule/@makor/@madrega for all 20 rules
- [x] T4: @encoding_note with ED-87-7-001…006 cross-references
- [x] T5: 8 scenario .hll files in .mistaber-artifacts/tests/
- [x] T6: 33 tests, all pass (765/765 full suite)
- [x] T7: dsl build — 0 warnings, 38 files compiled
- [x] T8: No direct ontology/ writes
- [x] T9: encoding-decisions-YD-87-7.yaml — 6 decisions, all 4 types
- [x] T10: All 7 artifacts present in .mistaber-artifacts/
- [x] T11: review-package Component 6 — all decisions approved

### Encoding Decisions (6/6 approved)
- [x] ED-87-7-001 (event_identification, definitive)
- [x] ED-87-7-002 (feature_selection, definitive)
- [x] ED-87-7-003 (category_assignment, definitive)
- [x] ED-87-7-004a (boundary_case, debatable)
- [x] ED-87-7-004b (boundary_case, debatable)
- [x] ED-87-7-004c (boundary_case, probable)
- [x] ED-87-7-005 (feature_selection, definitive)
- [x] ED-87-7-006 (boundary_case, probable) — added during review phase

*Review package v2.0 — completed 2026-05-01*
