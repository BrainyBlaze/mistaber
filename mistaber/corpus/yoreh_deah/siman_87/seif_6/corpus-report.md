# Corpus Report — YD 87:6
**Session:** yd_87-6  
**Date:** 2026-04-27 (revised 2026-04-28 — Maggid Mishneh / Rambam analysis; ArHaSh §87:25/26)  
**Complexity:** 4/5

---

## Text Summary

### Mechaber (Main Text)
Six cases exempt from d'oraita lashes for basar bechalav:

| Case | Hebrew | Patur Ground | Residual Issur |
|------|--------|--------------|----------------|
| Smoked mixture | מעושן | non_qualifying_bishul (safek Torah) | d_oraita — safek Torah (Maggid Mishneh) |
| Cooked in thermal springs of Tiberias | מבושל בחמי טבריה | non_qualifying_bishul (safek Torah) | d_oraita — safek Torah (Maggid Mishneh) |
| Meat in whey (thin fraction) | מי חלב | non_qualifying_chalav | derabanan issur achiila + bishul |
| Meat in milk of dead animal | חלב מתה | non_qualifying_chalav | derabanan issur achiila + bishul |
| Meat in milk of male animal | חלב זכר | non_qualifying_chalav | derabanan (behema) / heter (adam) |
| Blood cooked with milk | דם בחלב | blood_not_basar | d_oraita from issur dam; heter bishul + hanaah |

**Critical source (Maggid Mishneh on Rambam 9:6):**
- Comment 1 (smoked + thermal): *"המעושן בעיא דלא איפשיטא בירושלמי בנדרים — וידוע שספק תורה להחמיר ואין לוקין עליו. והמבושל בחמי טבריא — שהוא שוה למעושן."* → **Safek Torah**, not derabanan. Patur min hamelakot (safek = no lashes). Hanaah also assur (safek extends to all uses).
- Comment 2 (mei chalav / meitah / zachar / dam): *"פטור אבל אסור"* → derabanan issur achiila for these cases.

---

### Rema (Gloss) — Four-Level Normative Distinction

**Level 1 — Chalav zachar adam (human male milk): not milk at all**
- `חלב זכר לא מיקרי חלב כלל` — "not called milk at all" → fully permitted (heter), does not forbid the pot
- Talmudic basis: Makhshirin 6:5 — male milk not even a liquid for rendering seeds susceptible to impurity
- Gra (§17) supports via Makhshirin 6:5. Rema applies to human male milk (adam) only.

**Level 2 — Chalav zachar behema (male animal milk): derabanan**
- Shach §16 (Siftei Kohen): Rema's "lo mikri chalav" refers to human male milk (adam). Male animal milk (behema) = derabanan per Maggid Mishneh reading Rambam.
- Shach reconciliation: Rema and SA do not disagree — they address different sub-types.
- SA text says only "patur min hamelakot" — derabanan is **inferred** via Rambam → Maggid Mishneh → Shach §16 (not explicit in SA text).

**Level 3 — Chalav meitah + mei chalav (dead-animal milk + thin whey): derabanan**
- `אוסרים המאכל כחלב ממש` — these DO forbid the food like real milk (explicit in Rema's text)
- Even cooking them with meat is issur l'chatchila
- Chalav meitah includes post-shechita milk (Shach §14: no difference)
- Mei chalav = only the fully-diluted thin fraction (NOT nesiuvei dechalba — see SA 87:8 boundary)

**Level 4 — Smoked / thermal water / blood+milk**
- Smoked + thermal: **safek Torah** → issur achiila/bishul/hanaah at d_oraita level; patur min hamelakot (safek = no lashes).
- Blood+milk: **d'oraita issur achiila** from issur dam — NOT from basar bechalav (blood ≠ basar in gedi derivation, Chullin 113b). No basar bechalav bishul issur. Hanaah mutar (blood has no hanaah issur).
- Shach §15 MACHLOKET: Shach holds blood+milk = derabanan (basar bechalav framework). Mechaber/Rambam disagree. Encoded as annotation.

**Level 5 — Yesh omrim (four practical stringencies)**
Sourced from Hagahot Mordechai, Mahariv, Maharil:
1. Forbidden to stoke fire under a non-Jew's pot (Shach §18: extends to all foods)
2. Forbidden to mix meat/dairy dish wash waters (Shach §19: ONLY if rinse was boiling AND mixed hot; cold mixing = no issur)
3. The vessel used for head-washing (Shach §20: permits outright — washing hair ≠ hana'ah)
4. Pots from winter ovens (drops of meat+milk may splash)

**Final ruling:** `ובדיעבד אין לחוש` — bedieved no concern; even l'chatchila these are mere stringencies; lenient does not transgress.

---

## Talmudic Basis (Chullin 113b–114a)

Three occurrences of `בחלב אמו` ("in its mother's milk") each exclude one case (Shmuel):
- `ולא בחלב זכר` — not in milk of a male
- `ולא בחלב שחוטה` — not in milk of slaughtered animal (= chalav meitah)
- `ולא בחלב טמאה` — not in milk of non-kosher animal

Three occurrences of `גדי` also exclude: blood (dam), placenta, non-kosher animal meat.  
Whey (mei chalav) excluded separately: Chullin 114a — not defined as milk for this prohibition (Reish Lakish; Tosafot d.h. המבשל).

---

## Critical Boundary: מי חלב vs. נסיובי (87:8)

| Term | Definition | Status in 87:6 |
|------|-----------|----------------|
| **מי חלב** (mei chalav) | Fully diluted whey — after further heating, fat floats off, only water remains | **Patur** d'oraita; derabanan issur (Shach §17) |
| **נסיובי דחלבא** (nesiuvei) | Liquid separating from curd during cheese-pressing — still has dairy substance | **NOT** mei chalav; d'oraita issur per yesh omrim (SA 87:8) |

The `is_mei_chalav_mixture` predicate covers **only** `food_cat(F, mei_chalav_thin)`, explicitly not nesiuvei.

---

## Encoding Decisions Summary

| ID | Type | Choice (Final — Rev 3) |
|----|------|------------------------|
| ED-87-6-001 | event_identification | Two independent patur grounds (non_qualifying_chalav / non_qualifying_bishul / blood_not_basar) plus safek_torah distinction for smoked/thermal |
| ED-87-6-002 | feature_selection | Seven individual predicates after Shach §16 split of chalav_zachar into behema/adam; mei_chalav boundary with 87:8; cooking method axis (itan/chamei_tiberya) |
| ED-87-6-003 | category_assignment | Four-level: zachar_adam=heter(rema); zachar_behema=derabanan(mechaber); meitah+mei_chalav=derabanan(mechaber+rema); smoked/thermal=safek Torah d_oraita; dam=d_oraita from issur dam with heter bishul+hanaah |
| ED-87-6-004 | boundary_case | Include yesh omrim as chumra_only with Shach conditions; chalav meitah includes post-shechita; mei_chalav≠nesiuvei; mix_wash_waters conditional on hot_rinse; head_wash_vessel=weakest chumra |
| ED-87-6-005 | category_assignment (ashk_ah) | ArHaSh §87:25: safek Torah per Yerushalmi Nedarim 6:1 → d_oraita in ashk_ah world; rejects Shach/Levush (derabanan) and Pri Chadash (d'oraita with lashes); consistent with mechaber/rema encoding; preserved for provenance |

---

## Worlds Involved

| World | Position |
|-------|----------|
| `mechaber` | All 6 cases patur d'oraita lashes. Smoked+thermal: safek Torah → issur(achiila/bishul/hanaah, d_oraita). Dam: d_oraita issur achiila (from issur dam); heter bishul + hanaah. Chalav meitah/zachar_behema/mei_chalav: derabanan issur achiila + bishul; heter hanaah. |
| `rema` | Same as mechaber + Level 1: zachar_adam = full heter (lo mikri chalav). Level 5: yesh omrim = chumra_only. Bedieved: mutar. |
| `ashk_ah` | §87:25: smoked+thermal = safek Torah per Yerushalmi Nedarim 6:1 → issur(achiila/bishul/hanaah, d_oraita). Rejects Shach/Levush (derabanan). §87:26: chalav meitah/zachar/dam = derabanan achiila; bishul+hanaah mutar. §87:30: yesh omrim = mere chumrot. |
| `gra` | Smoked: Gra §13 cites Pri Chadash (Yerushalmi Shabbat 7) — smoking = bishul → d'oraita with lashes (vadai, not safek). Encoded as annotation. Zachar adam: aligns with Rema (Makhshirin 6:5). Thermal: no dispute — Gra §14 confirms ≠ bishul. |

---

## Talmudic Makorot — Complete @makor Table

| Rule ID | Predicate | @makor | Notes |
|---------|-----------|--------|-------|
| `r_smoked_issur_achiila` | `is_smoked_mixture` | `sa("yd:87:6")`, `maggid_mishneh("maachalot_asurot:9:6")`, `yeru("nedarim:6")`, `rambam("maachalot_asurot:9:6")` | Safek Torah; patur malkot annotation. Gra: vadai d_oraita with lashes (Yerushalmi Shabbat 7 + Pri Chadash). |
| `r_smoked_issur_hanaah` | `is_smoked_mixture` | `sa("yd:87:6")`, `maggid_mishneh("maachalot_asurot:9:6")`, `yeru("nedarim:6")` | Safek Torah extends to hanaah. |
| `r_thermal_issur_achiila` | `is_thermal_water_mixture` | `sa("yd:87:6")`, `maggid_mishneh("maachalot_asurot:9:6")`, `bab("shabbat:40b")`, `bab("pesachim:41a")` | Safek Torah; Gra §14 confirms ≠ bishul (no Gra dispute). |
| `r_chalav_meitah_issur_achiila` | `is_chalav_meitah_mixture` | `sa("yd:87:6")`, `bab("chullin:113b")`, `bab("shabbat:97b")`, `bab("chullin:111a")` | Derabanan. |
| `r_mei_chalav_issur_achiila` | `is_mei_chalav_mixture` | `sa("yd:87:6")`, `bab("chullin:114a")`, `bab("pesachim:43a")`, `bab("pesachim:111b")` | Derabanan. Shach §17: mei_chalav from cheese also derabanan. |
| `r_chalav_zachar_behema_issur_achiila` | `is_chalav_zachar_behema_mixture` | `sa("yd:87:6")`, `bab("chullin:113b")`, `rambam("maachalot_asurot:9:6")` | Derabanan inferred via Maggid Mishneh + Shach §16 (not explicit in SA text). |
| `r_chalav_zachar_adam_heter_achiila` | `is_chalav_zachar_adam_mixture` | `sa("yd:87:6")`, `mish("makhshirin:6:5")`, `bab("chullin:114a")` | Rema + Gra both support heter. |
| `r_dam_chalav_issur_achiila` | `is_dam_chalav_mixture` | `sa("yd:87:6")`, `maggid_mishneh("maachalot_asurot:9:6")`, `bab("chullin:113b")`, `bab("chullin:114a")` | D'oraita from issur dam (not basar bechalav). Shach §15 machloket: derabanan (annotation only). |
| `r_dam_chalav_heter_bishul` | `is_dam_chalav_mixture` | `sa("yd:87:6")`, `bab("chullin:113b")` | Dam ≠ basar → no basar bechalav bishul issur. |
| `r_smoked_issur_achiila_ashk_ah` | `is_smoked_mixture` | `ashk_ah("yd:87:25")`, `yeru("nedarim:6")` | ArHaSh §87:25: safek Torah; explicit makor for ashk_ah world. |

---

## Dependencies

**Required:** SA YD 87:6, Chullin 113b–114a, Rambam MT 9:6, **Maggid Mishneh on Rambam MT 9:6**, Shach YD 87:13–21, ArHaSh YD 87:25–26  
**Optional:** ArHaSh 87:30, Hagahot Mordechai, Mahariv, Maharil, Gra 87:13–19, Makhshirin 6:5, Yerushalmi Nedarim 6, Yerushalmi Shabbat 7
