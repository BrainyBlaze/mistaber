# Review Package — YD 87:6
**Session:** yd_87-6  
**Phase:** review  
**Date:** 2026-04-28  
**Reviewed by:** human (interactive)

---

## Executive Summary

**Reference:** Yoreh De'ah 87:6  
**Topic:** Exempt Cases from Basar BeChalav — Non-Qualifying Components and Cooking Methods

### Encoding Metrics

| Metric | Value |
|--------|-------|
| Rules Encoded | 46 (base + mechaber + rema + ashk_ah) |
| Worlds Covered | base, mechaber, rema, ashk_ah (Gra annotated, not full world) |
| Encoding Decisions | 5 (ED-87-6-001 through ED-87-6-005) |
| Mixture Predicates | 7 |
| Yesh Omrim Chumrot | 4 (+ conditional hot_rinse_condition) |
| Complexity Score | 4/5 |
| Test Suite | 46/46 ✅ · Regression 732/732 ✅ |
| Build | 37 files, 0 warnings |

### Pipeline Status

| Phase | Status |
|-------|--------|
| corpus-prep | ✅ Approved |
| hll-encode | ✅ Approved |
| validate | ✅ Approved |
| review | ✅ All items approved (2026-04-28) |

### Key Encoding Decisions

1. **ED-87-6-001** — Two independent patur grounds: non_qualifying_chalav (zachar/meitah/whey) and non_qualifying_bishul (smoking/thermal_water), plus blood_not_basar separate.
2. **ED-87-6-002** — Seven individual mixture predicates; chalav_zachar split into `behema` (derabanan) and `adam` (heter) after Shach §16 analysis.
3. **ED-87-6-003** — Four-level normative assignment; **Level 4 corrected to safek Torah** (Maggid Mishneh on Rambam 9:6) — NOT derabanan.
4. **ED-87-6-004** — `mix_wash_waters` chumra conditional on `hot_rinse_condition`; `mei_chalav` boundary excludes nesiuvei dechalba.
5. **ED-87-6-005** — ArHaSh §87:25 ashk_ah rules preserved for explicit Yerushalmi Nedarim 6 provenance.

---

## Source Verification

### SA YD 87:6 — Original Hebrew (Mechaber)

> **מחבר:** "המבשל בשר בחלב המת שחוטה (ובחלב) [ומחלב] זכר פטור... ובחמי טבריה... פטור... והמעשן פטור... ודם שבישלו בחלב פטור... ומי חלב עם הבשר פטור"
>
> *ואסורין מדרבנן* (those are nonetheless rabbinically forbidden)

**English summary (Sefaria):** Six cases exempt from d'oraita lashes: (1) smoked; (2) cooked in thermal spring waters; (3) milk of a dead/slaughtered animal; (4) milk of a male animal; (5) blood cooked with milk; (6) thin whey with meat. All six are patur from lashes but rabbinically forbidden.

**Key hermeneutic:** The phrase *ואסורין מדרבנן* applies to Levels 2 and 3 (chalav meitah, mei chalav, chalav zachar). The Maggid Mishneh on Rambam 9:6 establishes that Level 4 (smoked/thermal) is actually **safek Torah** — not derabanan.

### Rema Gloss — Key Hebrew

> "אבל חלב זכר... לא מיקרי חלב כלל ואין לאסור כלי שנפל לתוכו..."  
> *"...chalav zachar is not called milk at all, and one need not forbid a vessel into which it fell..."*

> "חלב המת וכן מי חלב... אוסרים המאכל כחלב ממש..."  
> *"...chalav hameitah and mei chalav...they forbid the food just like real milk..."*

### Maggid Mishneh on Rambam 9:6 — Decisive Sources

**Comment 1 (smoked + thermal):**
> "המעושן בעיא דלא איפשיטא בירושלמי בנדרים — וידוע שספק תורה להחמיר ואין לוקין עליו. והמבושל בחמי טבריא — שהוא שוה למעושן."

*"The smoked case is a question left unresolved in the Yerushalmi in Nedarim — and it is known that a Torah-level doubt [safek Torah] requires stringency, and one is not lashed for it. And that which is cooked in the thermal waters of Tiberias — it has the same status as the smoked."*

→ **Safek Torah, not derabanan.** Patur from lashes because it is a doubt, not because it is derabanan.

**Comment 2 (whey, meitah, zachar, dam):**
> "ובכל אלו נראה שסבור רבינו שהוא פטור אבל אסור וכן עיקר."

*"And in all of these [mei chalav, chalav meitah, chalav zachar, dam+chalav] it appears that the Rambam holds it is patur but assur [derabanan], and so is the main ruling."*

→ **Derabanan for Levels 2–3.** The *patur-aval-assur* principle of Shach §13 applies here, not to smoked/thermal.

### Derivation Chain

```mermaid
graph TD
    Torah["Torah: Lo tevashel gedi\nbehalav imo × 3\n(Shemot 23:19, 34:26; Devarim 14:21)"]

    YeruNedarim["Yerushalmi Nedarim 6:1\nQuestion on smoked food left OPEN\n(beit d'lo ifshita)"]
    YeruShabbat["Yerushalmi Shabbat 7\n'Roasting, frying, boiling, smoking\n— ALL included in bishul'\n(Pri Chadash + Gra)"]

    Gemara["Chullin 113b–114a\nThree 'behalav imo' exclusions:\n• chalav zachar\n• chalav meitah (shechutah)\n• chalav non-kosher\nGedi exclusion: blood ≠ basar\nWhey excluded (114a; Reish Lakish)"]
    Shabbat40["Shabbat 40b / Pesachim 41a\nThermal waters ≠ bishul\n(Shabbat leniency basis)"]
    Makhshirin["Makhshirin 6:5\nMale milk: not even a liquid\nfor tumah susceptibility\n→ supports Rema heter\n(Gra §17)"]

    Rambam["Mishneh Torah 9:6\n'מעושן...פטור; דם...פטור'\nAll cases: patur from lashes only\nNo explicit 'derabanan assur'"]
    MaggidMishneh["Maggid Mishneh on MT 9:6\nComment 1 (smoked + thermal):\n'בעיא דלא איפשיטא — ספק תורה\nלהחמיר ואין לוקין'\n→ SAFEK TORAH (not derabanan)\nComment 2 (whey/meitah/zachar/dam):\n'פטור אבל אסור' → derabanan"]

    SA_86["SA YD 87:6 — Mechaber\nSix patur cases:\n1. Smoked — safek Torah (d_oraita)\n2. Thermal — safek Torah (d_oraita)\n3. Mei chalav — derabanan\n4. Chalav meitah — derabanan\n5. Chalav zachar — derabanan (behema)\n6. Dam+chalav — d_oraita from issur dam"]

    Rema["Rema Gloss\n4-level distinction:\n• Zachar adam = lo mikri chalav → heter\n• Zachar behema = derabanan (Shach §16)\n• Meitah + mei chalav = derabanan\n• Yesh omrim (×4) = chumra_only\n• Bedieved: ein lachush"]

    Shach["Siftei Kohen 87:13–21\n§13: patur-aval-assur principle\n§15: dam MACHLOKET\n§16: zachar behema/adam split\n§19: wash waters — ONLY if hot\n§20: head_wash_vessel — mutar outright"]

    AHS_25["ArHaSh 87:25\nSmoked + thermal = safek Torah\nRejects Shach/Levush derabanan\nRejects Pri Chadash lashes\n→ d_oraita; patur min hamelakot"]

    Torah --> Gemara
    YeruNedarim --> MaggidMishneh
    YeruShabbat -->|"Pri Chadash"| Gra
    Gemara --> Rambam
    Shabbat40 --> Gra
    Makhshirin --> Rema
    Rambam --> MaggidMishneh
    MaggidMishneh --> SA_86
    SA_86 --> Rema
    Rema --> Shach
    YeruNedarim --> AHS_25
    MaggidMishneh --> AHS_25
```

### Key Commentaries

**Shach §13** (patur-aval-assur principle):
> All six cases of YD 87:6 are *patur min hamelakot* but there remains an issur achiila. For smoked and thermal water: the issur is safek Torah (not derabanan) per Yerushalmi Nedarim 6. For mei chalav, meitah, zachar behema, dam: patur aval assur = derabanan.

**Shach §15** (dam machloket):
> Shach holds dam+milk = derabanan as a basar bechalav category. Mechaber follows Rambam: the issur is d'oraita from issur dam itself (not basar bechalav). **Encoded as machloket annotation; mechaber primary ruling is d_oraita.**

**Shach §16** (chalav zachar split):
> Rema's "lo mikri chalav" refers to *adam* (human male milk). *Behema* zachar (male animal milk) = derabanan per Maggid Mishneh's reading of Rambam. This reconciles Rema and SA — they address different sub-types, not a machloket.

**ArHaSh §87:25** (ashk_ah world):
> "ואינו כן" — rejects Shach/Levush derabanan position. Rejects Pri Chadash (d'oraita with lashes). Holds safek Torah per Yerushalmi Nedarim 6:1. Consistent with Mechaber/Rema.

---

## Encoding Review

### Mixture Detection (base world, `seif_6.hll`)

```prolog
% Type 1: Male animal milk + any basar
is_chalav_zachar_behema_mixture(M) :-
    mixture_has_any_basar(M),
    mixture_has_chalav_zachar_behema(M).

% Type 2: Human male milk (lo mikri chalav)
is_chalav_zachar_adam_mixture(M) :-
    mixture(M),
    mixture_has_chalav_zachar_adam(M).

% Type 3: Dead-animal milk + basar
is_chalav_meitah_mixture(M) :-
    mixture_has_any_basar(M),
    mixture_has_chalav_meitah(M).

% Type 4: Thin whey + basar (NOT nesiuvei — see SA 87:8)
is_mei_chalav_mixture(M) :-
    mixture_has_any_basar(M),
    mixture_has_mei_chalav_thin(M).

% Type 5: Beheima+chalav by smoking
is_smoked_mixture(M) :-
    is_beheima_chalav_mixture(M),
    cooking_method_of(M, itan).

% Type 6: Beheima+chalav by thermal spring
is_thermal_water_mixture(M) :-
    is_beheima_chalav_mixture(M),
    cooking_method_of(M, chamei_tiberya).

% Type 7: Blood + milk
is_dam_chalav_mixture(M) :-
    mixture_has_dam(M),
    mixture_has_chalav(M).

% Safek bishul marker (itan only — Yerushalmi Nedarim 6 left open)
is_safek_bishul_method(M) :- is_smoked_mixture(M).

% Non-qualifying bishul derived from safek (l'chumra) or confirmed (thermal)
is_non_qualifying_bishul_method(M) :- is_safek_bishul_method(M).
is_non_qualifying_bishul_method(M) :- is_thermal_water_mixture(M).
```

### Level 4 — Smoked / Thermal (Safek Torah)

```prolog
% mechaber: safek Torah → d_oraita, patur min hamelakot
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_smoked_mixture(M).
annotation(mechaber, r_smoked_issur_achiila, safek_doraita_patur_malkot_yeru_nedarim_6).
asserts(mechaber, issur(bishul, M, d_oraita)) :- is_smoked_mixture(M).
asserts(mechaber, issur(hanaah, M, d_oraita)) :- is_smoked_mixture(M).
annotation(mechaber, r_smoked_issur_hanaah, safek_doraita_extends_to_hanaah).

% rema: same safek Torah (Rema does not dispute Mechaber on smoked/thermal)
asserts(rema, issur(achiila, M, d_oraita)) :- is_smoked_mixture(M).
asserts(rema, issur(bishul, M, d_oraita)) :- is_smoked_mixture(M).
asserts(rema, issur(hanaah, M, d_oraita)) :- is_smoked_mixture(M).

% thermal: same structure as smoked
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_thermal_water_mixture(M).
% ... (same pattern for bishul + hanaah; mechaber + rema)

% Gra: vadai d_oraita (Pri Chadash + Yerushalmi Shabbat 7) — annotation only
annotation(gra, r_smoked_issur_achiila, vadai_doraita_with_lashes_yeru_shabbat_7_pri_chadash).
```

### Level 4 — Blood + Milk (D'oraita from Issur Dam)

```prolog
% mechaber: d'oraita from issur dam; no bishul issur; hanaah mutar
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_dam_chalav_mixture(M).
annotation(mechaber, r_dam_chalav_issur_achiila, issur_dam_doraita_not_basar_bechalav).
asserts(mechaber, heter(bishul, M)) :- is_dam_chalav_mixture(M).   % dam ≠ basar
asserts(mechaber, heter(hanaah, M)) :- is_dam_chalav_mixture(M).  % blood: no hanaah issur

% Shach §15 machloket — annotation only, not primary ruling:
annotation(shach, r_dam_chalav_issur_achiila, machloket_shach_says_derabanan_yd87_15).

% rema: same as mechaber
asserts(rema, issur(achiila, M, d_oraita)) :- is_dam_chalav_mixture(M).
asserts(rema, heter(bishul, M)) :- is_dam_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_dam_chalav_mixture(M).
```

### Levels 3–1 (Derabanan / Heter)

```prolog
% Level 3: meitah + mei_chalav — derabanan achiila+bishul; heter hanaah
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_chalav_meitah_mixture(M).
asserts(mechaber, issur(bishul, M, d_rabanan)) :- is_chalav_meitah_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_chalav_meitah_mixture(M).
% ... (rema identical)

asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_mei_chalav_mixture(M).
asserts(mechaber, issur(bishul, M, d_rabanan)) :- is_mei_chalav_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_mei_chalav_mixture(M).
% ... (rema identical)

% Level 2: zachar behema — derabanan (inferred, not explicit in SA text)
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_chalav_zachar_behema_mixture(M).
annotation(mechaber, r_chalav_zachar_behema_issur_achiila, patur_explicit_derabanan_inferred_maggid_mishneh_shach16).
asserts(mechaber, issur(bishul, M, d_rabanan)) :- is_chalav_zachar_behema_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_chalav_zachar_behema_mixture(M).

% Level 1: zachar adam — full heter (Rema only; mechaber silent)
asserts(rema, heter(achiila, M)) :- is_chalav_zachar_adam_mixture(M).
asserts(rema, heter(bishul, M)) :- is_chalav_zachar_adam_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_chalav_zachar_adam_mixture(M).
```

### Yesh Omrim (Rema — 4 Chumrot)

```prolog
yesh_omrim_chumra_only(stoke_goy_pot).            % unconditional
yesh_omrim_chumra_only(head_wash_vessel).          % unconditional (Shach §20: mutar outright)
yesh_omrim_chumra_only(winter_oven_pots).          % unconditional
yesh_omrim_chumra_only(mix_wash_waters) :-         % CONDITIONAL (Shach §19)
    hot_rinse_condition(mix_wash_waters).
bedieved_heter(C) :- is_yesh_omrim_chumra_context(C).  % all four: bedieved mutar
```

### ASHK_AH World (ArHaSh §87:25)

```prolog
asserts(ashk_ah, issur(achiila, M, d_oraita)) :- is_smoked_mixture(M).
annotation(ashk_ah, r_smoked_issur_achiila_ashk_ah, safek_doraita_no_lashes_yeru_nedarim_6).
asserts(ashk_ah, issur(bishul, M, d_oraita)) :- is_smoked_mixture(M).
asserts(ashk_ah, issur(hanaah, M, d_oraita)) :- is_smoked_mixture(M).
annotation(ashk_ah, r_smoked_issur_hanaah_ashk_ah, arhas_87_25_safek_doraita_hanaah_assur_yeru_nedarim_6).
% ... (same pattern for thermal)
```

### Statement → Rule Traceability

| Statement | Rule ID | Predicate | World | Madrega |
|-----------|---------|-----------|-------|---------|
| Smoked = safek Torah | r_smoked_issur_achiila | issur(achiila, d_oraita) | mechaber/rema | d_oraita |
| Thermal = safek Torah | r_thermal_issur_achiila | issur(achiila, d_oraita) | mechaber/rema | d_oraita |
| Dam = d'oraita from issur dam | r_dam_chalav_issur_achiila | issur(achiila, d_oraita) | mechaber/rema | d_oraita |
| Dam: no bishul issur | r_dam_chalav_heter_bishul | heter(bishul) | mechaber/rema | — |
| Meitah/mei_chalav = derabanan | r_chalav_meitah_issur_achiila | issur(achiila, d_rabanan) | mechaber/rema | d_rabanan |
| Zachar behema = derabanan (inferred) | r_chalav_zachar_behema_issur_achiila | issur(achiila, d_rabanan) | mechaber | d_rabanan |
| Zachar adam = lo mikri chalav | r_chalav_zachar_adam_heter_achiila | heter(achiila) | rema | — |
| ArHaSh = safek Torah | r_smoked_issur_achiila_ashk_ah | issur(achiila, d_oraita) | ashk_ah | d_oraita |
| Gra = vadai d'oraita + lashes | annotation(gra, ...) | annotation | gra (annotated) | — |
| Shach §15 machloket (dam) | annotation(shach, ...) | annotation | shach (annotated) | — |
| mix_wash_waters conditional | r_yesh_omrim_mix_wash_waters | yesh_omrim_chumra_only | rema | — |
| bedieved heter all 4 | r_yesh_omrim_bedieved_heter | bedieved_heter | rema | — |

---

## Validation Evidence

### Test Results

| Suite | Passed | Failed | Total |
|-------|--------|--------|-------|
| seif_6 (test_yd_87_6.py) | 46 | 0 | 46 |
| Full regression (tests/) | 732 | 0 | 732 |
| Build | 0 warnings | — | 37 files |

### Test Coverage by Level

| Level | Tests | Coverage |
|-------|-------|----------|
| L4 smoked (mechaber) | 7 | detection + d_oraita achiila + hanaah assur + patur_malkot annotation + non_qualifying marker + safek_bishul marker + thermal NOT safek |
| L4 thermal (mechaber) | 3 | detection + d_oraita achiila+hanaah + non_qualifying marker |
| L4 dam (mechaber) | 3 | detection + d_oraita achiila + heter bishul+hanaah + no beheima_chalav |
| L4 ashk_ah | 5 | smoked achiila+hanaah+bishul + thermal achiila+hanaah |
| L4 rema | 3 | smoked + thermal + dam all d_oraita |
| L3 meitah | 5 | detection + derabanan + no d_oraita + heter_hanaah + rema variant |
| L3 mei_chalav | 4 | detection + derabanan + heter_hanaah + rema variant |
| L2 zachar_behema | 4 | detection + derabanan + no d_oraita + heter_hanaah |
| L1 zachar_adam | 3 | detection + heter rema + no issur rema |
| Yesh omrim | 6 | 4 chumrot + hot_rinse conditional + bedieved_heter |
| Boundary | 3 | standard still d_oraita + not non_qualifying + meitah no beheima |

### Sample Engine Output (mechaber world, smoked mixture)

```
Atoms (relevant):
- is_smoked_mixture(m1)
- is_safek_bishul_method(m1)
- is_non_qualifying_bishul_method(m1)
- asserts(mechaber, issur(achiila, m1, d_oraita))
- asserts(mechaber, issur(bishul, m1, d_oraita))
- asserts(mechaber, issur(hanaah, m1, d_oraita))
- annotation(mechaber, r_smoked_issur_achiila, safek_doraita_patur_malkot_yeru_nedarim_6)
```

### Sample Engine Output (mechaber world, dam+milk)

```
Atoms (relevant):
- is_dam_chalav_mixture(m3)
- asserts(mechaber, issur(achiila, m3, d_oraita))
- asserts(mechaber, heter(bishul, m3))
- asserts(mechaber, heter(hanaah, m3))
- annotation(mechaber, r_dam_chalav_issur_achiila, issur_dam_doraita_not_basar_bechalav)
- annotation(shach, r_dam_chalav_issur_achiila, machloket_shach_says_derabanan_yd87_15)
```

### Interactive Query Testing (MistaberEngine)

**Q1 — Smoked mixture (mechaber world):**
```
Facts: beef (beheima) + milk (chalav) + cooking_method_of(m1, itan)
is_smoked_mixture(m1)                                       ✅
is_safek_bishul_method(m1)                                  ✅
is_non_qualifying_bishul_method(m1)                         ✅
asserts(mechaber, issur(achiila, m1, d_oraita))             ✅
asserts(mechaber, issur(bishul,  m1, d_oraita))             ✅
asserts(mechaber, issur(hanaah,  m1, d_oraita))             ✅
asserts(rema,     issur(achiila, m1, d_oraita))             ✅
asserts(ashk_ah,  issur(achiila, m1, d_oraita))             ✅
annotation(mechaber, r_smoked_issur_achiila,
           safek_doraita_patur_malkot_yeru_nedarim_6)       ✅
```

**Q2 — Dam + milk (mechaber world):**
```
Facts: blood (dam) + milk (chalav)
is_dam_chalav_mixture(m2)                                   ✅
asserts(mechaber, issur(achiila, m2, d_oraita))             ✅  ← issur dam d'oraita
asserts(mechaber, heter(bishul,  m2))                       ✅  ← dam ≠ basar
asserts(mechaber, heter(hanaah,  m2))                       ✅  ← blood: no hanaah issur
asserts(rema,     issur(achiila, m2, d_oraita))             ✅
annotation(mechaber, r_dam_chalav_issur_achiila,
           issur_dam_doraita_not_basar_bechalav)             ✅
```

**Q3 — Zachar adam (rema world):**
```
Facts: human_milk (chalav_zachar_adam)
is_chalav_zachar_adam_mixture(m3)                           ✅
asserts(rema, heter(achiila, m3))                           ✅
asserts(rema, heter(bishul,  m3))                           ✅
asserts(rema, heter(hanaah,  m3))                           ✅  ← lo mikri chalav
```

**Q4 — Chalav meitah (mechaber world):**
```
Facts: lamb (beheima) + meitah_milk (chalav_meitah)
is_chalav_meitah_mixture(m4)                                ✅
asserts(mechaber, issur(achiila, m4, d_rabanan))            ✅
asserts(mechaber, issur(bishul,  m4, d_rabanan))            ✅
asserts(mechaber, heter(hanaah,  m4))                       ✅
asserts(rema,     issur(achiila, m4, d_rabanan))            ✅
asserts(rema,     heter(hanaah,  m4))                       ✅
```

**Machloket note:** Shach §15 dispute on dam (derabanan vs. d_oraita) is encoded as
`annotation(shach, r_dam_chalav_issur_achiila, machloket_shach_says_derabanan_yd87_15)` —
intentional design: cross-world machloket is encoded in the interpretations/shach layer,
not as a formal world asserts() dispute at seif level.

---

## Questions & Concerns

### Agent Uncertainty Flags

| Issue | Severity | Resolution |
|-------|----------|------------|
| Level 4 safek Torah encoding as d_oraita madrega | Medium | Pragmatic: engine has no probabilistic levels; d_oraita is the correct practical ruling for safek l'chumra. Annotation documents safek nature. |
| Level 2 zachar behema — derabanan inferred, not explicit | Low | SA text only says "patur min hamelakot". Derabanan inferred via Rambam → Maggid Mishneh → Shach §16. Annotation added per-rule. |
| Shach §15 machloket on dam | Low | Shach holds derabanan; Mechaber holds d_oraita from issur dam. Shach encoded as annotation only — practical halakha follows mechaber. |
| Gra world — smoked = vadai d'oraita | Info | Gra holds smoking = vadai bishul (not safek) → lashes applicable. Encoded as annotation; full Gra world override deferred to dsl/worlds/gra.hll. |
| ArHaSh ashk_ah rules identical to mechaber/rema | Info | Previous concern (unique hanaah issur) was wrong — mechaber/rema also have hanaah assur (safek Torah extends). ArHaSh rules preserved for explicit provenance, not practical divergence. |

### Open Items for Follow-Up

1. **Gra world seif_6 file** — full override for smoking = vadai d_oraita (with lashes) deferred to `dsl/worlds/gra.hll` or `dsl/corpus/yd_87/seif_6_gra.hll`.
2. **Shach interpretations layer** — Shach §16 reconciliation (zachar behema vs. adam) belongs in `dsl/interpretations/shach.hll` as `@interprets(shach, rema)` + `@interpretation`. Not encoded in this session.
3. **Corpus manifest** — `corpus-manifest.yaml` must receive a row for `87:6` during commit phase.

---

## Halachic Accuracy Checklist

*Presented interactively via AskUserQuestion — see below.*

| Item | Question | Status |
|------|----------|--------|
| H1 | Smoked/thermal = safek Torah (d_oraita, patur malkot)? | ✅ Approved |
| H2 | Dam+milk = d'oraita from issur dam (heter bishul + hanaah)? | ✅ Approved |
| H3 | Derabanan for meitah/mei_chalav (mechaber + rema)? | ✅ Approved |
| H4 | Chalav zachar adam = lo mikri chalav → full heter (Rema)? | ✅ Approved |
| H5 | Chalav zachar behema = derabanan (inferred via Maggid Mishneh/Shach §16)? | ✅ Approved |
| H6 | Yesh omrim (4 chumrot) correctly conditional? mix_wash_waters conditional? | ✅ Approved |
| H7 | Shach §15 machloket on dam handled correctly (annotation, not primary ruling)? | ✅ Approved |
| H8 | Makor chains complete and traceable? | ✅ Approved |

---

## Technical Accuracy Checklist

*Presented interactively — see below.*

| Item | Question | Status |
|------|----------|--------|
| T1 | All 7 predicates `@declare`d; new food_category/enum values registered? | ✅ Approved |
| T2 | Non-qualifying chalav types use distinct food_cat → `mixture_has_chalav` does NOT fire? | ✅ Approved |
| T3 | `is_non_qualifying_bishul_method` correctly scoped (mechaber/rema world; Gra annotated)? | ✅ Revised + Fixed (is_safek_bishul_method added for itan) |
| T4 | `subcategory(dam, parve)` added — schema trichotomy constraint satisfied? | ✅ Approved |
| T5 | Build: 0 warnings; ruff: clean? | ✅ Approved |
| T6 | Rule IDs follow naming convention (topic-based, not siman-seif)? | ✅ Approved |
| T7 | `@encoding_note` cross-references all 5 decision IDs? | ✅ Approved |

---

## Encoding Decisions Review

| ID | Type | Confidence | Status |
|----|------|-----------|--------|
| ED-87-6-001 | event_identification | definitive | ✅ Approved |
| ED-87-6-002 | feature_selection | definitive | ✅ Approved |
| ED-87-6-003 | category_assignment | definitive | ✅ Approved |
| ED-87-6-004 | boundary_case | probable | ✅ Approved |
| ED-87-6-005 | category_assignment | probable | ✅ Approved |

*Decision details and interactive review — see below.*

---

## Session-Completion Readiness (Preview for Commit Phase)

| Check | Status |
|-------|--------|
| DSL source `dsl/corpus/yd_87/seif_6.hll` exists | ✅ |
| Archive path `corpus/yoreh_deah/siman_87/seif_6/` reachable | ✅ (will be created on commit) |
| `corpus-manifest.yaml` row for `87:6` planned | ⚠️ Must be added during commit phase |
