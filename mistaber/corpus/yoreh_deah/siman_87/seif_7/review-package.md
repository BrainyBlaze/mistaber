---
phase: review
reference: "YD 87:7"
assembled_at: "2026-06-02T10:00:00+00:00"
assembled_by: "Mistaber encoding agent"
---

# Review Package: YD 87:7 — Shlil and Exempt Animal Parts

---

## Component 1: Executive Summary

**Reference:** Yoreh Deah 87:7
**Topic:** Shlil (fetal tissue) and the exempt animal parts list in the context of basar bechalav

### Encoding Metrics

| Metric | Value |
|--------|-------|
| Named Rules | 19 |
| Helper Predicates | 13 (base helpers, no @rule) |
| New `@declare` predicates | 14 |
| New `@sort` types | 2 (food_part_type, bone_texture) |
| New `@enum` values | 12 food_part_type + 2 bone_texture |
| Worlds Covered | base (helpers), mechaber, rema, ashk_ah |
| Machloket Count | 2 (hollow bone: M"Y vs Bl"Y; ben pekua: AH vs opposing) |
| Encoding Decisions | 8 (1 event_id, 2 feature_selection, 1 category_assign, 4 boundary) |
| Complexity Score | 7/10 |

### Status
- Corpus Preparation: ✅ Approved
- HLL Encoding: ✅ Approved
- Validation: ✅ Approved (15/15 QA questions pass; 1 encoding fix applied)

### Key Decisions
1. **ED-87-7-001:** Shlil modeled as `food_type(beheima) + is_shlil(F)` — inherits all d'oraita rules automatically (Chullin 113b: גדי לרבות את השליל)
2. **ED-87-7-003:** Exempt parts (shilya, or, gidin, atzamot, etc.) as `food_type(non_basar_behema_part)` — prevents d'oraita from firing; triggers dedicated d'rabanan rules per Shach §22
3. **ED-87-7-004b:** Special skins safek d'oraita + `not is_special_skin_chalav_mixture(M)` guard on heter hanaah rules (encoding fix validated in Q015)
4. **ED-87-7-006:** Bone hardness (kashim/rakhim) as separate `bone_texture` attribute in ashk_ah world — AH YD 87:29 "ken nire li" ruling on shishim bitul

---

## Component 2: Source Verification

### Original Hebrew Text (SA YD 87:7)
```
המבשל שליל בחלב חייב וכן האוכלו.
אבל המבשל שיליא או עור וגידים ועצמות ועיקרי קרנים וטלפים הרכים פטור
וכן האוכלם פטור
```

### English Translation
"One who cooks a fetus [shlil] in milk is liable [d'oraita], and similarly one who eats it.
But one who cooks a placenta [shilya], or skin, sinews, bones, the hard parts of the horns, or soft hooves — is exempt [patur d'oraita], and similarly one who eats them is exempt."

### Source Chain

```mermaid
graph TD
    T["Torah: Shemot 23:19 / 34:26<br/>לא תבשל גדי בחלב אמו"] --> CH["Chullin 113b (Shmuel)<br/>גדי — לרבות את השליל<br/>גדי — להוציא את השיליא"]
    CH --> RM["Rambam MA 9:7<br/>shlil = d'oraita"]
    CH --> RM4["Rambam MA 4:18<br/>exempt list not fit for eating"]
    RM4 --> RM421["Rambam MA 4:21<br/>special skins = kevasar d'oraita"]
    RM --> SA["SA YD 87:7 (Mechaber)<br/>shlil = chayav; exempt list = patur"]
    SA --> SH22["Shach §22<br/>patur d'oraita but assur d'rabanan"]
    SH22 --> AH29["AH YD 87:28-29<br/>ben pekua d'oraita; bone hardness; marrow safek"]
    SA --> PMG["PMG SD 87:22:2<br/>special skins safek d'oraita tzarich iyun"]
    SA --> PT["PT YD 87:15<br/>special skins tzarich iyun"]
```

### Commentary Excerpts

#### Shach (Siftei Kohen) YD 87:22
> "פטור — אבל איסורא מיהא איכא דרבנן דהא מסיק בגמרא ביישל ואכל בשר בהמה טמאה ודגים וחגבים... ה"ה לענין שיליא ועור וגידים ועצמות"

Translation: "Patur — but there is nevertheless a d'rabanan prohibition; as the Gemara concludes: one who cooked and ate non-kosher meat, fish, locusts... the same applies to shilya, skin, sinews, and bones."

Classification: **normative commentary** — extends SA's patur to d'rabanan assur (key for ED-87-7-003).

#### Peri Megadim SD 87:22:2
> "יש להסתפק... שהרי עורותיהן כבשרן... ה"ה לענין בב"ח אפשר שאסור באכילה ובהנאה, וצריך עיון"

Translation: "There is a safek... since their skins are like their flesh... similarly for basar bechalav, perhaps they are forbidden for eating and benefit — requires further investigation."

Classification: **safek encoding** — PMG raises the question but does not resolve it (tzarich iyun). Source for ED-87-7-004b.

#### Arukh HaShulchan YD 87:28-29
> §28: "ובן פקועה... נראה דלענין בשר בחלב הדין כמו שליל... כיון שהיתה האם בחייה בשעת חליבה — שם חלב אמו עליה"
> §29: "עצם חלול שנתבשל בחלב... ובעצם רך נראה דצריך שישים; דמשום העצם בלבד אם היא קשה נראה דאין צריך שישים בדיעבד"

Classification: **authoritative acharonim** — AH resolves ben pekua and introduces bone hardness distinction. Both encode as AH-world rules.

---

## Component 3: Encoding Review

### Base World Helpers (no `@rule` — structural derivations)

```prolog
% ---- Shlil marker ----
is_shlil(F) :- food(F), food_part_type(F, shlil).
is_shlil(F) :- food(F), food_part_type(F, ben_pekua).

% ---- Basar status ----
is_basar_for_bb(F) :- food(F), food_type(F, beheima).
is_non_basar_part(F) :- food(F), food_type(F, non_basar_behema_part).

% ---- Special skins ----
is_special_skin(F) :- food(F), food_part_type(F, or_shlil).
is_special_skin(F) :- food(F), food_part_type(F, or_tachat_alya).
is_special_skin(F) :- food(F), food_part_type(F, or_beit_haboshet).

% ---- Moach (marrow) — explicit entity ----
is_moach(F) :- food(F), food_part_type(F, moach).
food_type(F, beheima) :- is_moach(F).      % moach = basar mamash d'oraita
is_basar_for_bb(F) :- is_moach(F).

% ---- Mixture detection ----
is_non_basar_part_chalav_mixture(M) :-
    mixture_has_non_basar_part(M), mixture_has_chalav(M).

is_special_skin_chalav_mixture(M) :-
    mixture(M), contains(M, F), food(F), is_special_skin(F), mixture_has_chalav(M).

is_hollow_bone_mixture(M) :-
    mixture(M), contains(M, B), food(B),
    food_part_type(B, atzamot), is_hollow_bone(B), mixture_has_chalav(M).

is_marrow_safek_doraita(M) :-
    is_hollow_bone_mixture(M), contains(M, B), food(B),
    food_part_type(B, atzamot), usually_has_marrow(B).

mixture_has_soft_bone(M) :-
    mixture(M), contains(M, B), food(B),
    food_part_type(B, atzamot), bone_texture(B, rakhim), mixture_has_chalav(M).
```

### Mechaber World Rules (6 named rules)

```prolog
% Exempt list — d'rabanan (Shach §22)
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(mechaber, issur(bishul, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(mechaber, heter(hanaah, M)) :-
    is_non_basar_part_chalav_mixture(M), not is_special_skin_chalav_mixture(M).
    % ↑ GUARD: prevents heter+issur coexistence for special skins (Q015 fix)

% Special skins — safek d'oraita (PMG/PT/AH all tzarich iyun)
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_special_skin_chalav_mixture(M).
asserts(mechaber, issur(hanaah, M, d_oraita)) :- is_special_skin_chalav_mixture(M).

% Hollow bone + usually_has_marrow — safek d'oraita (AH §29, M"Y machmir)
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_marrow_safek_doraita(M).
```

**Shlil:** No separate mechaber rules needed — `food_type(F, beheima)` on shlil causes `is_beheima_chalav_mixture(M)` to fire, and existing mechaber.hll rules assert d'oraita for bishul + achila + hanaah automatically.

### Rema World Rules (6 named rules)

Rema has no gloss on SA 87:7 — rules parallel mechaber exactly (confirmed: independent `asserts(rema, ...)` rules, not inheritance):
```prolog
asserts(rema, issur(achiila, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(rema, issur(bishul, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_non_basar_part_chalav_mixture(M), not is_special_skin_chalav_mixture(M).
asserts(rema, issur(achiila, M, d_oraita)) :- is_special_skin_chalav_mixture(M).
asserts(rema, issur(hanaah, M, d_oraita)) :- is_special_skin_chalav_mixture(M).
asserts(rema, issur(achiila, M, d_oraita)) :- is_marrow_safek_doraita(M).
```

### Ashk_AH World Rules (7 named rules)

```prolog
% Ben pekua — d'oraita (AH §28, Nodeh BiYehuda Tinyana §36)
asserts(ashk_ah, issur(achiila, M, d_oraita)) :-
    mixture(M), contains(M, F), food(F),
    is_shlil(F), food_part_type(F, ben_pekua), mixture_has_chalav(M).
% + machloket annotation: opposing view treats ben pekua like chalav shchuta

% Exempt list — d'rabanan (AH confirms Shach §22)
asserts(ashk_ah, issur(achiila, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(ashk_ah, issur(bishul, M, d_rabanan)) :- is_non_basar_part_chalav_mixture(M).
asserts(ashk_ah, heter(hanaah, M)) :- is_non_basar_part_chalav_mixture(M), not is_special_skin_chalav_mixture(M).

% Special skins — safek d'oraita (AH §29: yesh ladonam kevasar, tzarich iyun)
asserts(ashk_ah, issur(achiila, M, d_oraita)) :- is_special_skin_chalav_mixture(M).

% Hollow bone — safek d'oraita (AH §29 explicit)
asserts(ashk_ah, issur(achiila, M, d_oraita)) :- is_marrow_safek_doraita(M).

% Soft bone → shishim bitul required bedieved (AH §29, ken nire li)
asserts(ashk_ah, requires_shishim_bitul(M)) :- mixture_has_soft_bone(M).
```

### Statement → Rule Traceability

| SA Statement | Rule ID | Predicate | World(s) |
|---|---|---|---|
| "המבשל שליל בחלב חייב" | (mechaber.hll) | `is_beheima_chalav_mixture` | base/mechaber/rema |
| Shach §22: d'rabanan for exempt list | `r_non_basar_part_issur_achiila` | `issur(achiila,M,d_rabanan)` | mechaber/rema/ashk_ah |
| Rema 87:1: d'rabanan = mutar b'hanaah | `r_non_basar_part_heter_hanaah` | `heter(hanaah,M)` | mechaber/rema/ashk_ah |
| PMG/PT/AH: special skins safek | `r_special_skin_issur_achiila` | `issur(achiila,M,d_oraita)` | mechaber/rema/ashk_ah |
| AH §28: ben pekua d'oraita | `r_ben_pekua_doraita_ashk_ah` | `issur(achiila,M,d_oraita)` | ashk_ah |
| AH §29: marrow safek | `r_marrow_safek_issur_achiila` | `issur(achiila,M,d_oraita)` | mechaber/rema/ashk_ah |
| AH §29: soft bone shishim | `r_soft_bone_requires_shishim_ashk_ah` | `requires_shishim_bitul(M)` | ashk_ah |

### World Inheritance Diagram

```mermaid
graph TD
    BASE["base<br/>is_shlil, is_basar_for_bb<br/>mixture detection helpers"] --> MECH["mechaber<br/>+ d'rabanan for exempt list<br/>+ safek d'oraita for special skins<br/>+ marrow safek rule"]
    BASE --> REMA["rema<br/>+ same as mechaber<br/>(no gloss on 87:7)"]
    MECH --> SEFYO["sefardi_yo<br/>(inherits mechaber)"]
    REMA --> ASHK_MB["ashk_mb<br/>(inherits rema)"]
    REMA --> ASHK_AH["ashk_ah<br/>+ ben pekua d'oraita<br/>+ soft bone shishim<br/>(extends rema)"]
```

---

## Component 4: Validation Evidence

### QA Exam Results

| Category | Q#s | Passed | Failed |
|---|---|---|---|
| Positive (shlil / moach d'oraita) | Q001, Q007, Q011, Q012 | 4/4 | 0 |
| Negative (shilya, atzamot d'rabanan) | Q002, Q003, Q010 | 3/3 | 0 |
| Machloket (M"Y vs Bl"Y; ben pekua) | Q004, Q006, Q009 | 3/3 | 0 |
| Safek (special skins, hollow bone) | Q005, Q006, Q015 | 3/3 | 0 |
| Boundary (soft bone, moach explicit) | Q008, Q013, Q014, Q015 | 4/4 | 0 |
| **Total** | **Q001–Q015** | **15/15** | **0** |

### Resolved Issues

| Q# | Type | Description | Fix |
|----|------|-------------|-----|
| Q015 | encoding_wrong | `heter(hanaah)` + `issur(hanaah,d_oraita)` simultaneously for special skins (or_tachat_alya) | Added `not is_special_skin_chalav_mixture(M)` guard to `r_non_basar_part_heter_hanaah` in mechaber/rema/ashk_ah |
| Q009 | translation_wrong | Translation implied rema inherits from mechaber | Clarified: rema has independent parallel rule (`r_rema_bb_beheima_achiila`) |

### Tech Health

| Test Suite | Tests | Result |
|---|---|---|
| `test_tech_health.py` (not perf) | 19 | ✅ All pass |
| `test_path_discipline.py` | 1 | ✅ Pass |
| `test_tech_health_yd_87_7.py` | 4 | ✅ All pass |
| `test_yd_87_7.py` (smoke) | 2 | ✅ Both pass |

### Sample Engine Output (Q001: shlil + milk → mechaber)

```json
{
  "atoms": [
    "is_shlil(shlil_veal)",
    "is_beheima_chalav_mixture(m1)",
    "holds(issur(achiila,m1,d_oraita),mechaber)",
    "holds(issur(bishul,m1,d_oraita),mechaber)",
    "holds(issur(hanaah,m1,d_oraita),mechaber)"
  ],
  "metadata_source": "xclingo_output"
}
```

### Sample Engine Output (Q002: shilya + milk → d'rabanan only)

```json
{
  "atoms": [
    "is_non_basar_part(shilya_stew_meat)",
    "is_non_basar_part_chalav_mixture(m2)",
    "holds(issur(achiila,m2,d_rabanan),mechaber)",
    "holds(issur(bishul,m2,d_rabanan),mechaber)",
    "holds(heter(hanaah,m2),mechaber)"
  ],
  "metadata_source": "xclingo_output"
}
```

---

## Component 5: Questions & Concerns

### Open Questions from Corpus Preparation

#### Q1: Rema gloss on SA 87:7
**Status:** Resolved in translation (Q009).
Rema has **no gloss** on SA 87:7. Rema's parallel d'oraita rules in rema world come from the general beheima bechalav framework (mechaber.hll/rema.hll), not from seif_7.hll. This is correctly encoded.

#### Q2: AH §29 "ואפילו עצמות קשים" — hard bones still d'rabanan
**Status:** Confirmed in encoding.
AH explicitly says hard bones (kashim) remain d'rabanan despite no shishim bitul requirement. This is correctly encoded: `r_non_basar_part_issur_achiila_ashk_ah` fires for ALL atzamot (regardless of hardness); `r_soft_bone_requires_shishim_ashk_ah` adds the bitul requirement only for rakhim bones.

#### Q3: Machloket M"Y vs Bl"Y on hollow bone
**Status:** Annotated, not encoded as separate machloket worlds.
Minchat Yaakov (responsa 16) is machmir; Belei Yosef (responsa 99) is meikel. PMG sides with machmir. Encoded via `annotation(belei_yosef, ...)` on the main rule. No separate Bl"Y world — annotation pattern is appropriate for minority responsa positions.

### Agent Uncertainty Flags

| Flag | Severity | Status |
|------|----------|--------|
| ED-87-7-004b: special skins — all three poskim leave tzarich iyun | Medium | Flagged as debatable; safek encoding with annotation is appropriate |
| ED-87-7-004a: ben pekua — AH d'oraita vs opposing view | Medium | Machloket annotation on rule; opposing view not encoded separately (outside SA scope) |
| Sefardi_yo world: YY does not explicitly address shlil/shilya distinction | Low | sefardi_yo inherits mechaber; no YY-specific ruling known |

### Session-Completion Readiness

| Check | Status |
|-------|--------|
| DSL source: `mistaber/dsl/corpus/yd_87/seif_7.hll` | ✅ Exists, encoding matches validation artifacts |
| Archive path: `mistaber/corpus/yoreh_deah/siman_87/seif_7/` | ✅ Exists (corpus-prep artifacts already there) |
| `corpus-manifest.yaml` update planned for commit phase | ⚠️ Required in commit phase — without it, session not complete |

---

## Halachic Accuracy Checklist

| Item | Reviewer Status |
|------|----------------|
| HA-1: Ruling Accuracy | ✅ Verified correct |
| HA-2: Conditions Complete | ✅ Verified correct |
| HA-3: Exceptions Encoded | ✅ Verified correct |
| HA-4: Madrega Correct | ✅ Verified correct (with condition: d_oraita + annotation(safek...) documents practical chumra, not vadai d'oraita — confirmed by reviewer 2026-06-02) |
| HA-5: Machloket Positions | ✅ Verified correct |
| HA-6: Makor Chain | ✅ Verified correct |
| HA-7: Context Sensitivity | ✅ Verified correct |
| HA-8: Practical Alignment | ✅ Verified correct |

**Halachic Accuracy: 8/8 PASSED**

## Technical Accuracy Checklist

| Item | Reviewer Status |
|------|----------------|
| TA-1: Predicates used correctly | ✅ Verified correct |
| TA-2: Variables & NAF | ✅ Verified correct |
| TA-3: World Inheritance | ✅ Verified correct |
| TA-4: Style & Rule IDs | ✅ Verified correct |
| TA-5: Override Mechanism | ✅ Verified correct (NAF guard is correct pattern; no override needed) |
| TA-6: Vocabulary Directives | ✅ Verified correct |
| TA-7: Build Clean | ✅ Verified correct |

**Technical Accuracy: 7/7 PASSED**

## Encoding Decisions Review

| ID | Type | Confidence | Reviewer Status | Notes |
|----|------|------------|----------------|-------|
| ED-87-7-001 | event_identification | definitive | ✅ Approved | |
| ED-87-7-002 | feature_selection | definitive | ✅ Approved | Makor verified: MA 4:18 for exclusion logic (correct), MA 9:7 for shlil d'oraita (separate rule) |
| ED-87-7-003 | category_assignment | definitive | ✅ Approved | |
| ED-87-7-004a | boundary_case | debatable | ✅ Approved | Ben pekua d'oraita in ashk_ah world correct per AH §28 |
| ED-87-7-004b | boundary_case | debatable | ✅ Approved | Safek d'oraita + Q015 guard fix confirmed correct |
| ED-87-7-004c | boundary_case | probable | ✅ Approved | Machmir default (PMG/AH/M"Y majority) correct |
| ED-87-7-005 | feature_selection | definitive | ✅ Approved | Two-path encoding (explicit moach vs hollow bone safek) reflects AH's distinction |
| ED-87-7-006 | boundary_case | probable | ✅ Approved | bone_texture attribute correctly separates issur-level from bitul-level |

**Encoding Decisions: 8/8 APPROVED (all 4 decision types represented)**

Decision types coverage:
- event_identification: ED-87-7-001 ✅
- feature_selection: ED-87-7-002, ED-87-7-005 ✅
- category_assignment: ED-87-7-003 ✅
- boundary_case: ED-87-7-004a, ED-87-7-004b, ED-87-7-004c, ED-87-7-006 ✅
