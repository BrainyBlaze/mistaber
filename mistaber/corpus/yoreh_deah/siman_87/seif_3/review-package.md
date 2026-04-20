# Review Package — YD 87:3

**Reference:** Shulchan Arukh, Yoreh De'ah 87:3
**Topic:** Scope of basar bechalav — species classification, tamei+tahor, almond-milk maras-ayin
**Session:** 687d3b39-20f1-487b-afec-b18588f75241
**Date:** 2026-04-20

---

## 1. Executive Summary

### Encoding Metrics

| Metric | Value |
|---|---|
| Rules Encoded (seif 87:3 specific) | 32 |
| New Predicates | 21 |
| New Worlds | 2 (bach, minhag_ashk_fish_dairy) |
| Worlds Covered | base, mechaber, rema, bach, minhag_ashk_fish_dairy |
| Machloket | 3 (m1: tamei-tahor Shach-vs-Bach, m2: fish-dairy sakana resolved, m3: fish-dairy minhag) |
| Complexity Score | 7/10 |
| Encoding Decisions | 5 (3 definitive, 2 probable, 0 debatable) |
| Tests Added | 24 |
| Regression | 730/730 PASS |

### Pipeline Status
- Corpus Preparation: approved
- HLL Encoding: approved (rev 2 -- architectural cleanup)
- Validation: approved (rev 2 -- holds/2 semantics, positive controls, minhag validation)

### Key Accomplishments
1. **Taz 87:3 textual correction** -- removed erroneous `r_bb_dag_sakana` from mechaber world (BY scribal error); fish+dairy now correctly fully mutar in all canonical worlds
2. **Tamei+tahor cross-mixture** -- new predicates for kashrut_status propagation; heter(bishul,hanaah) in mechaber; Bach chumra as separate world
3. **Rema almond-milk maras-ayin** -- warning-atom semantics (heter remains, marker is observable signal)
4. **Chagav (locusts)** -- added to food_category enum; treated identically to dag per Mishna Chullin 8:1
5. **Minhag layer** -- Ashkenazi fish-dairy avoidance as Kripke world with epistemic provenance (historical_basis + disputed_basis)

---

## 2. Source Verification

### Original Hebrew Text (SA YD 87:3)

> אינו נוהג אלא בבשר בהמה טהורה בחלב בהמה טהורה. אבל בשר טהורה בחלב טמאה או בשר טמאה בחלב טהורה מותרים בבישול ובהנאה. ובשר חיה ועוף אפילו בחלב טהורה מותר בבישול ובהנאה ואף באכילה אינו אסור אלא מדרבנן. אבל דגים וחגבים אין בהם איסור אפילו מדרבנן.
>
> **הגה:** ונהגו לעשות חלב משקדים ומניחים בה בשר עוף הואיל ואינו רק מדרבנן אבל בשר בהמה יש להניח אצל החלב שקדים משום מראית העין כמו שנתבאר לעיל סי' ס"ו לענין דם.

### Semantic Decomposition (6 statements)

| ID | Type | Author | Hebrew Key Phrase | Encoding |
|---|---|---|---|---|
| s1 | SCOPE_LIMITATION | Mechaber | אינו נוהג אלא בבשר בהמה טהורה בחלב בהמה טהורה | d'oraita narrowed to beheima+beheima |
| s2 | HETER | Mechaber | מותרים בבישול ובהנאה | tamei+tahor cross: heter(bishul,hanaah) |
| s3 | ISSUR_DRABBANAN | Mechaber | ואף באכילה אינו אסור אלא מדרבנן | chaya/of: issur(achiila, d_rabanan) |
| s4 | HETER_FULL | Mechaber | אין בהם איסור אפילו מדרבנן | dag/chagav: full heter all actions |
| s5 | MARAS_AYIN_RULE | Rema | ומניחים בה בשר עוף | of+almond-milk: no marker |
| s6 | MARAS_AYIN_CHUMRA | Rema | יש להניח אצל החלב שקדים | beheima+almond-milk: marker required |

### Derivation Chain

```
Torah (Shemot 23:19, 34:26, Devarim 14:21) -- 3 verses -> 3 issurim
  -> Mishna Chullin 8:1 (103b:16) -- "all meat except fish/chagav"
    -> Gemara Chullin 104a:7 (Rav Ashi) -- "some d'oraita, some d'rabanan"
      -> Rambam MA 9:3-5 -- beheima=d'oraita, chaya/of=d'rabanan, dag/chagav=mutar
        -> Tur YD 87 + Beit Yosef
          -> SA YD 87:3 + Rema gloss
```

Chain depth: 6 levels. Complete to Torah.

### Key Commentary

| Commentary | Classification | Key Contribution |
|---|---|---|
| Shach 87:3:1 | QUALIFICATION | Rejects Bach: tamei+tahor has NO d'rabanan BB layer |
| Taz 87:3 | TEXTUAL_CORRECTION | BY "fish+dairy sakana" is scribal error for "fish+meat" |
| Baer Hetev 87:3 | CLARIFICATION | Summarizes Shach-Bach; aligns with Shach |
| Ben Ish Hai Behaalotcha 5:1 | EXTENSION | Sefardi chumra: maras-ayin for tamei+tahor cooking |
| Arukh HaShulchan 87:8 | CLARIFICATION | d'rabanan BB permits hanaah via malicha/kevisha |

---

## 3. Encoding Review

### File Architecture

| File | Role | Rule Blocks |
|---|---|---|
| `dsl/corpus/yd_87/seif_3.hll` | Helper predicates + vocabulary (base world) | 1 meta |
| `dsl/worlds/mechaber.hll` | Normative asserts: dag/chagav heter, tamei+tahor heter | 8 new |
| `dsl/worlds/rema.hll` | dag/chagav heter, almond-milk maras-ayin | 11 new |
| `dsl/worlds/bach.hll` | Bach chumra: tamei+tahor d'rabanan BB | 3 |
| `dsl/worlds/minhag_ashk_fish_dairy.hll` | Minhag chumra + epistemic provenance | 2 + meta |
| `dsl/schema/sorts.hll` | chagav enum + subcategory | schema |

### Architectural Decisions (Rev 2)
- **base world:** shared structural facts ONLY, no normative asserts
- **bach / minhag_ashk_fish_dairy:** Kripke worlds (in `worlds/`), NOT interpretation overlays
- **requires_maras_ayin_marker/2:** warning atom (derived=true), NOT integrity constraint
- **Tests:** `holds/2` semantic assertions with positive-control pattern

### Statement -> Rule Traceability

| Statement | Rule IDs | World |
|---|---|---|
| s1 (beheima scope) | r_bb_beheima_species_scope | base (meta) |
| s2 (tamei+tahor heter) | r_bb_tamei_tahor_heter_{bishul,hanaah}_mechaber, r_rema_bb_tamei_tahor_heter_{bishul,hanaah} | mechaber, rema |
| s3 (chaya/of d'rabanan) | r_bb_{of,chaya}_{achiila,bishul_mutar,hanaah_mutar} (pre-existing) | mechaber, rema |
| s4 (dag/chagav full heter) | r_bb_dag_full_heter_mechaber_{achiila,bishul,hanaah}, r_rema_bb_dag_full_heter_{achiila,bishul,hanaah}, + chagav parallels | mechaber, rema |
| s5 (of+almond no marker) | r_rema_bb_of_substitute_{heter,heter_bishul} | rema |
| s6 (beheima+almond marker) | r_rema_bb_beheima_substitute_{heter,heter_hanaah,maras_ayin} | rema |

---

## 4. Validation Evidence

### Test Results (rev 2)

| Category | Passed | Failed | Total |
|---|---|---|---|
| New tests (test_yd_87_3.py) | 24 | 0 | 24 |
| Pre-existing regression | 706 | 0 | 706 |
| **Total** | **730** | **0** | **730** |

### Sample Query Results

**Fish+dairy in mechaber:**
```
holds(heter(bishul, m2), mechaber) = True
holds(heter(achiila, m2), mechaber) = True
holds(sakana(m2), mechaber) = False   <-- Taz correction
```

**Beheima+almond-milk in rema:**
```
holds(heter(bishul, m4), rema) = True
holds(requires_maras_ayin_marker(m4, beheima), rema) = True   <-- warning atom
```

**Tamei+tahor in bach world:**
```
holds(issur(achiila, m3, d_rabanan), bach) = True     <-- Bach chumra
holds(issur(achiila, m3, d_rabanan), mechaber) = False <-- canonical rejects
```

**Minhag isolation:**
```
holds(chumra(achiila, m8, minhag_maris), minhag_ashk_fish_dairy) = True
holds(chumra(achiila, m8, minhag_maris), mechaber) = False   <-- isolated
historical_basis(minhag_ashk_fish_dairy, fish_dairy_avoidance, beit_yosef("yd:87")) = True
disputed_basis(fish_dairy_avoidance, taz("yd:87:3"), scribal_error) = True
```

---

## 5. Questions & Findings

### Open Questions for Future Phases
1. **Ben Ish Hai nevela/terefa chumra** -- deferred to future sefardi_yo encoding (per ED-87-3-002)
2. **Imitation-milk taxonomy** -- coconut/soy/oat alongside almond as generic non-chalav analog? Current: only almond as canonical placeholder
3. **Cross-siman dependencies** -- YD 66 (blood maras-ayin), YD 92 (chanan), YD 110 (chatichah hareuyah), OC 173 (fish+meat sakana). Not encoded, referenced only

### Pre-existing Finding (documented, not fixed in this session)
**Base World Registry Gap** -- `base` absent from `base.yaml` because grammar requires parent for `@world_def`. See `finding-base-world-registry-gap.md`. Decision: Option E (document now, grammar fix tracked as future infrastructure).

---

## 6. Encoding Decisions Review

| ID | Type | Choice | Confidence | Status |
|---|---|---|---|---|
| ED-87-3-001 | event_identification | Mixture-centric predicates | definitive | pending review |
| ED-87-3-002 | feature_selection | species x kashrut_status x action | definitive | pending review |
| ED-87-3-003 | category_assignment | Mechaber canonical + Bach/minhag layers | probable | pending review |
| ED-87-3-004 | boundary_case | Strict Torah defs + chagav=dag + almond-milk=parve | probable | pending review |
| ED-87-3-005 | category_assignment | maras_ayin as warning atom | definitive | pending review |

---

## 7. Checklists — All Approved

### Halachic Accuracy — APPROVED (8/8)

| # | Item | Status |
|---|---|---|
| 1 | s1 scope: d'oraita only beheima-tahor+chalav-tahor + NAF guard | Verified |
| 2 | s2 tamei+tahor: heter(bishul,hanaah), achiila silent (tamei per se) | Verified |
| 3 | s3 chaya/of: issur(achiila, d_rabanan) + heter(bishul,hanaah) | Verified |
| 4 | s4 dag/chagav: full heter, no sakana (Taz correction) | Verified |
| 5 | s5-s6 Rema maras-ayin: of=no marker, beheima=warning atom | Verified |
| 6 | Madrega levels correct per source chain | Verified |
| 7 | Makor: all rules have makor() | Verified |
| 8 | Machloket: m1 shach-vs-bach, m3 mechaber-vs-minhag | Verified |

Additional verifications:
- Chalav+chalav scenario: BB system silent (correct)
- Tamei+tahor: heter bishul+hanaah, achiila NOT asserted (tamei per se, not BB)
- Reverse cross (tamei basar + tahor chalav): identical behavior
- NAF guard (rev 3): eliminates d'oraita issur for cross-mixtures in ALL worlds

### Technical Accuracy — APPROVED (11/11)

| # | Item | Status |
|---|---|---|
| 1 | Predicates: 21 new with @declare, base.yaml updated | Verified |
| 2 | Variables: M bound, no unsafe vars | Verified |
| 3 | NAF: not is_tamei_tahor_cross_mixture(M) safe (CWA) | Verified |
| 4 | World inheritance: bach->mechaber, minhag->mechaber | Verified |
| 5 | No stale override/3 (removed with dag-sakana fix) | Verified |
| 6 | Style: topic-based rule IDs (r_bb_*, r_rema_bb_*, r_bach_*) | Verified |
| 7 | Comments: NAF guard rationale, Taz correction, warning-atom | Verified |
| 8 | @declare/@sort/@enum for all new vocabulary | Verified |
| 9 | @encoding_note x13 with ED-87-3-* cross-refs | Verified |
| 10 | Build: 0 warnings, 30 files compiled | Verified |
| 11 | Tests: 24 new (holds/2 + positive controls) + 730 regression | Verified |

### Encoding Decisions — ALL 5 APPROVED (4/4 types covered)

| ID | Type | Confidence | Reviewer Status |
|---|---|---|---|
| ED-87-3-001 | event_identification | definitive | **Approved** |
| ED-87-3-002 | feature_selection | definitive | **Approved** |
| ED-87-3-003 | category_assignment | probable | **Approved** |
| ED-87-3-004 | boundary_case | probable | **Approved** |
| ED-87-3-005 | category_assignment | definitive | **Approved** |

---

## 8. Review Outcome

**Status: APPROVED FOR COMMIT**

All three checklists passed. Encoding accurately represents SA YD 87:3 with proper world scoping, Taz textual correction applied, maras-ayin as warning atom, and minority positions preserved in separate Kripke worlds with epistemic provenance.

**Reviewed by:** Human reviewer (interactive AskUserQuestion)
**Date:** 2026-04-20
