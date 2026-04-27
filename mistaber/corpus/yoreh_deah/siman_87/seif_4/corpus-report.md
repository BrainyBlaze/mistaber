# Corpus Report: SA YD 87:4 — Chalav Isha and Mara'it Ayin

**Session:** yd_87-4  
**Siman:** 87  
**Seif:** 4  
**Date:** 2026-04-23  
**Phase:** corpus-prep

---

## Primary Text

**Hebrew (Mechaber):**
> אסור לבשל בחלב אשה מפני מראית העין ואם נפל לתוך התבשיל בטל ואין צריך שיעור

**Translation:** It is forbidden to cook meat in a woman's milk, due to mara'it ayin (appearance of impropriety). If such milk fell into food, it is batel (nullified), and no specific shiur (quantity) is required.

**Rema gloss (Hebrew):**
> ונראה לפי זה דכל שכן דאסור לבשל לכתחלה בחלב טמאה או בשר טמא בחלב טהור — ודוקא בשר בהמה — אבל בעוף דרבנן אין לחוש

**Translation:** It follows a fortiori that it is forbidden to cook with milk from a non-kosher animal (chalav temei'ah) or non-kosher meat (basar tamei) with kosher milk. This applies specifically to beheima (domesticated livestock); regarding poultry (of), which is only d'rabanan, there is no concern.

---

## Talmudic Basis

**Chullin 113b:** The Torah's three repetitions of "lo tevashel gedi bachalev imo" explicitly exclude:
- Milk of a non-kosher animal: "bechaleiv imo — velo bechaleiv teme'ah"
- (By extension) human milk — since it cannot be "mother's milk" in the halachic sense

Both chalav isha and chalav temei'ah are therefore at most d'rabanan. The SA YD 87:4 prohibition rests entirely on mara'it ayin, not on basar bechalav per se.

---

## Commentary Analysis

### Taz (Turei Zahav) on YD 87:5 [= comment on seif 4]
**Position:** Disputes Rema's kal vachomer.  
**Argument:** Mara'it ayin applies only when each ingredient is individually kosher — the mixture then resembles a d'oraita violation. When one ingredient is inherently non-kosher (chalav temei'ah, basar tamei), no observer would assume a standard basar bechalav mixture; hence no mara'it ayin. Additionally, non-kosher milk is visually distinguishable (AZ 35b: kosher milk = white, non-kosher = greenish).  
**Practical ruling:** Chalav temei'ah + kosher meat: no mara'it ayin prohibition. (He agrees the prohibition on chalav isha applies, since chalav isha is individually permissible once separated.)

### Shach (Siftei Kohen) on YD 87:7:1 [= comment on seif 4, tamei question]
**Position:** Agrees with Taz's underlying reasoning (mara'it ayin only for individually-kosher items) but notes one cannot be lenient against Rema's explicit ruling without strong need.  
**Practical note:** Where there is a genuine need (refuah/medical), leniency is possible since the prohibition is purely mara'it ayin.

### Shach on YD 87:8:1 [= comment on Rema's of/beheima limitation]
**Position:** Disputes Rema's limitation of mara'it ayin to beheima only.  
**Argument:** Per SA YD 100:6 and the Rashba, there is no distinction between beheima and of for mara'it ayin. Both the Rashba and the Mechaber (in YD 100:6) treat them identically.

### Beur HaGra on YD 87:9 [= brief cross-reference]
References YD 66:10 for the bitul-without-shiur principle. The GRA links the leniency to the general principle that d'rabanan prohibitions based on appearance (mara'it ayin) are batel even without the standard 1:60 ratio.

---

## Halachic Structure

### Ruling 1: Mechaber — Chalav Isha (Core)
| Attribute | Value |
|-----------|-------|
| Subject | Cooking meat with chalav isha (human breast milk) |
| Action | bishul (cooking) |
| Prohibition | d'rabanan |
| Reason | mara'it ayin |
| Bitul | batel without shiur (no quantity threshold) |
| Authority | Mechaber (Shulchan Aruch) |
| World | mechaber |

### Ruling 2: Rema — Chalav Temei'ah Extension (A-Fortiori)
| Attribute | Value |
|-----------|-------|
| Subject | Chalav temei'ah + any meat; or basar tamei + kosher milk |
| Scope | Beheima only (not of/poultry) |
| Prohibition | d'rabanan (kal vachomer from chalav isha) |
| Reason | mara'it ayin |
| Authority | Rema |
| World | rema |
| Machloket | Taz disputes this entirely |

### Ruling 3: Rema — Of/Beheima Distinction
| Attribute | Value |
|-----------|-------|
| Subject | Of (poultry) + chalav mixtures |
| Ruling | No mara'it ayin concern |
| Basis | Poultry-milk is d'rabanan; mara'it ayin applies only to d'oraita-resembling mixtures |
| Authority | Rema |
| World | rema |
| Machloket | Shach disputes — extends mara'it ayin to of as well |

---

## New Ontology Elements Required

| Element | Type | Where |
|---------|------|--------|
| `chalav_isha` | @enum value in food_category | dsl/schema/sorts.hll |
| `issur_reason_type` | new @enum | dsl/schema/sorts.hll |
| `issur_reason` | @declare predicate | dsl/schema/sorts.hll |
| `is_isha_chalav_mixture` | @declare predicate | dsl/corpus/yd_87/base.hll |
| `bitul/2` | @declare predicate | dsl/corpus/yd_87/seif_4.hll |
| `rule_bitul_shiur/2` | @declare predicate | dsl/corpus/yd_87/seif_4.hll |

---

## Machloketim Summary

| Dispute | Позиция А | Позиция Б |
|---------|-----------|-----------|
| Халав темеа + маарит аин | Рема: ассур (каль вахомер) | Таз: мутар (нет маарит аин при некошерном ингредиенте) |
| Оф/беэма — охват маарит аин | Рема: только беэма | Шах: также оф (SA 100:6) |
| Шиур батуль халав иша | Мехабер + **Пери Тоар**: батель без шиура (даже если большинство) | **Арух hа-Шульхан + Ливуш**: нужен ров (большинство блюда), без 60× |

### Пери Тоар и Арух hа-Шульхан о батуле (Каф hа-Хаим 87:30)
> **Пери Тоар (פרי תאר):** *"...גם שיהיה רוב בחלב ממה שבקדרה"* — бitul без шиура, даже если халав иша составляет бо́льшую часть смеси.  
> **Арух hа-Шульхан (+ Ливуш):** требует ров — большинства блюда над халав иша, чтобы молоко не ощущалось в смеси. Но 60× **не требуется**.  
> Логика Арух hа-Шульхан: при батуле мааарит аин необходима хотя бы минимальная необнаруживаемость. Пери Тоар возражает: поскольку запрет полностью д'рабанан и основан на видимости, само попадание случайного молока устраняет маарит аин вне зависимости от количества.

---

## Source Chain

See `corpus-chain-YD-87-4.mermaid` for full derivation chain.

---

## Encoding Decision Summary

| ID | Type | Decision |
|----|------|---------|
| ED-87-4-001 | event_identification | Both Mechaber + Rema clauses in one file, separate @rule blocks |
| ED-87-4-002 | feature_selection | chalav_isha as new food_category enum value |
| ED-87-4-003 | category_assignment | d_rabanan + issur_reason(R, marit_ayin) predicate |
| ED-87-4-004 | boundary_case | Both machloketim encoded: Taz-Rema and Shach-Rema |
| ED-87-4-005 | boundary_case | Bitul shiur machloket: Peri Toar (mashehu) vs Aruch HaShulchan + Levush (rov, no 60×) |
