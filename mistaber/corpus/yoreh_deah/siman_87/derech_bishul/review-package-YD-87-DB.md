# Review Package: YD 87 — Derech Bishul (דרך בישול)

## 1. Executive Summary

**Reference:** Yoreh Deah 87 — Derech Bishul (concept)
**Topic:** דרך בישול as condition for de-oraita status of basar bechalav

### Encoding Metrics
| Metric | Value |
|--------|-------|
| Rules Encoded | 19 (9 new + 3 modified + 6 derived + 1 meta) |
| New Predicates | 16 |
| Worlds Covered | base, mechaber, shita_rashba |
| Complexity Score | 8/10 |
| Tests | 18/18 passing |

### Status
- Corpus Preparation: Approved
- HLL Encoding: Approved
- Validation: Passed (SAT, all semantic checks, all queries)

### Key Decisions
1. **ED-001:** Two independent functions on M — Definer (Rashba) + Limiter (Rava)
2. **ED-002:** cooking_method_type 6 values; toldot_ha_esh NOT in base
3. **ED-003:** Tur positive d_rabanan; Rashba agrees, adds ta'am (not restriction)
4. **ED-004:** Atomic package + encoding_gap safety mechanism

## 2. Source Verification

### Original Hebrew Text (Tur YD 87:1)
```
והוציא איסור אכילה בלשון בישול לומר שאינו אסור מן התורה אלא דרך בישול
אבל מדרבנן אסור בכל ענין
```

### Key Source — Rashba (Torat HaBayit 3:4:1)
```
דבר תורה אין בשר בחלב אסור אלא דרך בישול
אבל לערב בצונן ולאכול מותר
ואפילו לבשלו בכלי שני דבר תורה מותר לפי שאין כלי שני מבשל
...
גזרו חכמים שלא לאכול בשר עם חלב אפילו בצונן שמא יעלה באלפס ראשון
```

### Derivation Chain
```
Torah (lo tevashel x3)
  → Chullin 108a (Rava: דרך בישול אסרה תורה — limiter)
  → Chullin 115b (Beit R' Yishmael: 3x structure)
  → Yerushalmi Nedarim 6:1 (be'ayot: meusshan, chamei_tverya)
    → Rambam MA 9:6 (ein lokin)
    → Maggid Mishneh (connects to Yerushalmi)
  → Rashba Torat HaBayit 3:4:1 (positive formulation + kli sheni + gezera)
    → Tur YD 87:1 (codification + bekhol inyan)
      → Beit Yosef 87:2 (attributes to Rashba)
        → SA YD 87:1 (operative halacha)
```

## 3. Encoding Review

### Files Modified/Created
| File | Action | Description |
|------|--------|-------------|
| `dsl/schema/sorts.hll` | Modified | +3 sorts, +3 enums |
| `dsl/corpus/yd_87/derech_bishul.hll` | Created | Core encoding: 16 predicates, 5 architecture levels |
| `dsl/worlds/mechaber.hll` | Modified | Added `is_bishul_act(M, mechaber)` to 3 beheima d_oraita rules |
| `dsl/interpretations/shita_rashba.hll` | Created | kli_sheni boundary + ta'am documentation |

### Architecture (5 levels)
```
Level 0: cooking_method_of(M, Method) — physical property of mixture
Level 1: derech_bishul_class/safek — per-world via asserts/holds (Kripke)
Level 2: is_bishul_act(M, W) / is_safek_bishul_act(M, ST, W) — derived
Level 3: blocked_limud — Rava's limiter on Abaye's taamo ke-ikaro
Level 4: Tur bekhol_inyan (positive d_rabanan) + safek_issur markers
```

### Mechaber Modification
```hll
% BEFORE (original):
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% AFTER (with derech bishul condition):
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M),
    is_bishul_act(M, mechaber).    % ← ADDED
```

### Rashba Interpretation
```hll
@interprets(shita_rashba, mechaber)

% kli_sheni = vadai_lo for de-oraita (Rashba's chidush)
asserts(shita_rashba, derech_bishul_class(kli_sheni, vadai_lo)).

% NOTE: Rashba agrees with bekhol inyan for de-rabanan.
% Ta'am (shema ya'ale) is rationale, not restriction.
% No override on d_rabanan.
```

## 4. Validation Evidence

### Test Results
| Category | Passed | Failed |
|----------|--------|--------|
| Positive (esh→d_oraita) | 6 | 0 |
| Negative (tzonein→only d_rabanan) | 3 | 0 |
| Textual Safek (meusshan) | 4 | 0 |
| Factual Safek (unknown) | 1 | 0 |
| Rashba Interpretation | 3 | 0 |
| Blocked Limud | 1 | 0 |
| **Total** | **18** | **0** |

### Semantic Checks
| Check | Status |
|-------|--------|
| Grounding | PASSED (61ms) |
| Satisfiability | SAT (718 atoms) |
| World Inheritance | PASSED (7/7 worlds) |
| Makor Integrity | PASSED (57 rules, 78 makors) |
| Vocabulary | PASSED (0 undeclared) |
| Decision Completeness | PASSED (4/4 types) |

### Query Verification
| Query | Result |
|-------|--------|
| esh → mechaber d_oraita | PASS |
| tzonein → no d_oraita | PASS |
| tzonein → d_rabanan | PASS |
| meusshan → safek_issur(textual) | PASS |
| unknown → safek_issur(factual) | PASS |
| Rashba kli_sheni classified | PASS |
| Blocked limud present | PASS |
| Cross-world comparison | PASS |

### Performance
- Average query: 69ms (10 runs)

## 5. Questions & Concerns

### Resolved During Review
1. **metugan removed from base** — no direct BB makor (Yerushalmi be'aya is about nedarim only)
2. **Rashba override removed** — Rashba agrees with bekhol inyan; ta'am is rationale, not restriction
3. **chamei_tverya confidence noted** — through Maggid Mishneh, not direct makor

### Open / Future Scope
1. **safek_issur → safek engine** — safek_issur is currently a marker; connection to policy_route → din_status needs separate session
2. **metugan** — unclassified in base; per-posek classification in future
3. **toldot_ha_esh** — not in base (no consensus); per-world in future
4. **maliach/kavush** — separate axis with own halachic equivalence logic

## 6. Encoding Decisions Review

| ID | Type | Choice | Confidence | Status |
|----|------|--------|------------|--------|
| ED-87-DB-001 | event_identification | Two functions on M (Definer + Limiter) | definitive | Approved |
| ED-87-DB-002 | feature_selection | cooking_method_type + derech_class + safek_type | definitive | Approved |
| ED-87-DB-003 | category_assignment | Positive d_rabanan; Rashba agrees, adds ta'am | probable | Approved |
| ED-87-DB-004 | boundary_case | Atomic package + encoding_gap | definitive | Approved |

### ED-87-DB-003 Review Note
Originally proposed as "Rashba restricts_scope override on flat d_rabanan". Corrected during review:
Rashba's «אפילו בצונן» illustrates breadth of bekhol inyan, not restriction. «שמא יעלה» is rationale, not condition. Override removed. Rashba now adds kli_sheni for de-oraita only + documents ta'am.


## 7. Textual Review — Text ↔ Encoding Comparison

Does the formalization match the actual lashon of the sources?

### Tur YD 87:1
| Source Text | Encoding | Match? | Notes |
|------------|----------|--------|-------|
| «שאינו אסור מן התורה אלא דרך בישול» | `is_bishul_act(M, W)` as condition on `issur(..., d_oraita)` | Yes | Condition correctly applied to mechaber de-oraita rules |
| «אבל מדרבנן אסור בכל ענין» | `asserts(mechaber, issur(Action, M, d_rabanan))` unconditional | Yes | Positive assertion, not derived from NOT |
| «והוציא איסור אכילה בלשון בישול» | Two-function architecture: Definer + Limiter | Yes | Lashon bishul → both achila condition + limud scope |

### Rashba, Torat HaBayit 3:4:1
| Source Text | Encoding | Match? | Notes |
|------------|----------|--------|-------|
| «אפילו לבשלו בכלי שני דבר תורה מותר» | `interpreted_derech_bishul_class(rashba, kli_sheni, vadai_lo)` | Yes | Interpretation-scoped, not world fact |
| «לפי שאין כלי שני מבשל» | `@encoding_note` + `@interpretation adds_condition` | Yes | Documented as rationale |
| «גזרו חכמים... אפילו בצונן שמא יעלה באלפס ראשון» | `@encoding_note` only — no operational override | Yes | Ta'am = rationale, not condition. Rashba agrees with bekhol inyan |

### Rava, Chullin 108a
| Source Text | Encoding | Match? | Notes |
|------------|----------|--------|-------|
| «דרך בישול אסרה תורה» | `blocked_limud(from(bb), to(taamo_ke_ikaro), reason(...))` | Yes | Encoded as limiter on Abaye's specific limud, not universal |

### Yerushalmi Nedarim 6:1
| Source Text | Encoding | Match? | Notes |
|------------|----------|--------|-------|
| «מעושן מהו שיהא בו משום בשר בחלב» | `asserts(base, derech_bishul_safek(meusshan, textual))` | Yes | Be'aya de-lo ifshita |
| «מהו שיהא מותר בתבשיל שנתבשל בה מי טבריה» | `asserts(base, derech_bishul_safek(chamei_tverya, textual))` | Partial | Via Maggid Mishneh, not direct. Lower confidence noted |
| «מהו שיהא מותר במטוגן» | NOT encoded in base | Correct | Be'aya is about nedarim, not BB. Removed in review |

### Divergences Found: 0 material
No encoding contradicts its source. One lower-confidence item noted (chamei_tverya).

## 8. Conceptual Review — Category Separation

Are the categories cleanly separated? No mixing of world, interpretation, safek, status, scope?

| Concept | Category | Implementation | Clean? |
|---------|----------|---------------|--------|
| derech_bishul_class | World-level classification | `asserts(W, derech_bishul_class(Method, Class))` via holds | Yes |
| derech_bishul_safek | World-level safek marker | `asserts(W, derech_bishul_safek(Method, textual))` | Yes |
| interpreted_derech_bishul_class | Interpretation-scoped | Standalone fact, NOT in any world | Yes |
| is_bishul_act | Derived from classification | Rule, not assertion | Yes |
| safek_issur | Derived marker | Marker only, not connected to policy engine | Yes — noted as future scope |
| blocked_limud | Meta-level limiter | Standalone fact, world-neutral | Yes |
| encoding_gap | Meta-level safety | Derived from NOT holds (intentional OWA negation) | Yes |
| issur(Action, M, d_rabanan) | Normative assertion | `asserts(mechaber, ...)` positive | Yes — not from NOT |
| Rashba kli_sheni | Interpretation overlay | NOT `asserts(shita_rashba, ...)`, IS `interpreted_derech_bishul_class(rashba, ...)` | Yes |

**Category mixing found: None.** Rashba correctly separated from world-level after review correction.

## 9. Normative Review — Madrega, Machloket, Pluralism

### Madrega Preservation
| Rule | Expected Madrega | Encoded | Correct? |
|------|-----------------|---------|----------|
| beheima+chalav de-oraita | d_oraita | `@madrega(d_oraita)` + `is_bishul_act` condition | Yes |
| bekhol_inyan | d_rabanan | `@madrega(d_rabanan)` | Yes |
| meusshan safek | safek de-oraita | `safek_issur(..., d_oraita, textual)` | Yes |

### Machloket / Pluralism
| Position | Preserved? | How |
|----------|-----------|-----|
| Tur: bekhol inyan (blanket d_rabanan) | Yes | Positive assertion in mechaber |
| Rashba: gezera with ta'am (agrees on scope) | Yes | @encoding_note + @interpretation annotation |
| Rashba: kli_sheni = vadai_lo | Yes | `interpreted_derech_bishul_class` — separate layer |
| Rambam: ein lokin (two readings) | Yes | Documented in corpus-sources, encoded as textual safek |
| Yerushalmi: meusshan be'aya | Yes | textual safek in base |

**No position collapsed.** Multiple readings preserved where sources diverge. Rashba and Tur both represented without merging.

### Plural Positions NOT Collapsed
- Rambam's two readings of «אין לוקין» — both preserved as alternatives
- toldot_ha_esh — NOT in base precisely because no consensus
- metugan — removed from base because different domain (nedarim vs BB)

## 10. Provenance Review — Source Chain for Key Conclusions

### Conclusion 1: `holds(issur(achiila, M, d_oraita), mechaber)` when bishul_al_ha_esh
```
holds(issur(achiila,m1,d_oraita), mechaber)
  ← holds_via(inherited(base), ..., mechaber)  [via accessible(mechaber, base)]
  ← asserts(mechaber, issur(achiila, M, d_oraita))  [in worlds/mechaber.hll]
    ← is_beheima_chalav_mixture(M) ∧ is_bishul_act(M, mechaber)
      ← cooking_method_of(M, bishul_al_ha_esh)
      ← holds(derech_bishul_class(bishul_al_ha_esh, vadai_ken), mechaber)
        ← inherited from base
          ← asserts(base, derech_bishul_class(bishul_al_ha_esh, vadai_ken))
  ← rule(r_bb_beheima_achiila)
    ← makor(r_bb_beheima_achiila, sa("yd:87:1"))
    ← madrega(r_bb_beheima_achiila, d_oraita)
    ← scope(r_bb_beheima_achiila, mechaber)
```

### Conclusion 2: `holds(issur(achiila, M, d_rabanan), mechaber)` (bekhol inyan)
```
holds(issur(achiila,m1,d_rabanan), mechaber)
  ← holds_via(asserted, ..., mechaber)
  ← asserts(mechaber, issur(achiila, M, d_rabanan))  [in corpus/yd_87/derech_bishul.hll]
    ← is_beheima_chalav_mixture(M)  [unconditional — bekhol inyan]
  ← rule(r_tur_bekhol_inyan_achiila)
    ← makor(r_tur_bekhol_inyan_achiila, tur("yd:87:1"))
    ← madrega(r_tur_bekhol_inyan_achiila, d_rabanan)
    ← scope(r_tur_bekhol_inyan_achiila, mechaber)
```

### Conclusion 3: `interpreted_derech_bishul_class(rashba, kli_sheni, vadai_lo)`
```
interpreted_derech_bishul_class(rashba, kli_sheni, vadai_lo)
  ← standalone fact in interpretations/shita_rashba.hll
  ← @interpretation(shita_rashba, r_bb_beheima_achiila, adds_condition, kli_sheni_not_bishul)
    ← makor(interpretation(shita_rashba, r_bb_beheima_achiila), rashba_torat_habayit("3:4:1"))
  ← @interprets(shita_rashba, mechaber)
```

### Conclusion 4: `blocked_limud(from(basar_bechalav), to(taamo_ke_ikaro_deoraita), reason(...))`
```
blocked_limud(from(basar_bechalav), to(taamo_ke_ikaro_deoraita), ...)
  ← standalone fact in corpus/yd_87/derech_bishul.hll
  ← @encoding_note: "Rava blocks Abaye's limud"
  ← Source: Chullin 108a:5 (Rava), Sanhedrin 4b:16 (Rav Acha)
```

**All key conclusions have complete source chains.**

## 11. Unresolved Item Dispositions

| Item | Disposition | Rationale |
|------|------------|-----------|
| metugan classification | **DEFER** | No direct BB makor. Future: per-posek classification |
| toldot_ha_esh in base | **DEFER** | No consensus. Future: per-world when poskim encoded |
| safek_issur → safek engine | **DEFER** | Marker created. Connection = separate session scope |
| maliach/kavush axis | **DEFER** | Separate mechanism. Not part of derech bishul concept |
| Rambam two readings | **ACCEPT as-is** | Both readings documented. Encoded as textual safek |
| chamei_tverya confidence | **ACCEPT with note** | Lower confidence documented. Through M.Mishneh |


## 12. Halachic Accuracy Checklist
- [x] Ruling accuracy: derech bishul as condition for de-oraita matches Tur/SA/Rashba
- [x] Conditions complete: cooking method required for de-oraita beheima rules
- [x] Exceptions: meusshan/chamei_tverya as textual safek from Yerushalmi
- [x] Madrega correct: d_oraita with is_bishul_act, d_rabanan bekhol inyan
- [x] Machloket: Rashba/Tur distinction preserved (mechanism, not scope)
- [x] Makor chain: complete from Torah through SA
- [x] Practical alignment: encoded rules produce correct outputs for all tested scenarios

## 13. Technical Accuracy Checklist
- [x] Predicates: all 16 new with @declare
- [x] Variables: properly scoped
- [x] World inheritance: Kripke additive (asserts/holds/endorsed/inherited)
- [x] @interprets: first usage, compiler handles correctly
- [x] encoding_gap: unclassified ≠ heter
- [x] Build: 0 errors, 2 warnings (intentional holds negation)
- [x] Rule IDs: topic-based naming (r_tur_bekhol_inyan_*, r_rava_limiter_*)
- [x] @encoding_note with decision IDs
