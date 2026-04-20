# Corpus Report: YD 87:1 — Basar Bechalav Core Prohibition

## Reference
- **Siman:** 87 (Basar Bechalav)
- **Seif:** 1
- **Topic:** The Three Torah Prohibitions of Meat and Milk (Cooking, Eating, Benefit)
- **Hebrew:** בשר בחלב — איסור בישול אכילה והנאה

## Primary Source

### Shulchan Aruch Text (Hebrew)
> כתוב בתורה לא תבשל גדי בחלב אמו ג' פעמים — אחד לאיסור בישול, ואחד לאיסור אכילה, ואחד לאיסור הנאה. והוציא אכילה בלשון בישול לומר שאינו אסור מן התורה אלא דרך בישול, אבל מדרבנן אסור בכל ענין.

### Rema Gloss
> כל בשר בחלב שאינו אסור מן התורה — מותר בהנאה (טור וארוך כלל ל')

### English Translation (Sefaria Community)
> It is written in the Torah: "you will not cook a kid in the milk of its mother" three times; once for the prohibition of cooking, once for the prohibition of eating, and once for the prohibition of receiving benefit. The prohibition of eating is presented in the language of cooking, to say that there is no prohibition from the Torah unless it is in a manner of cooking, but rabbinically it is forbidden in every way. **GLOSS:** All meat and milk mixtures that are not forbidden from the Torah are permitted to benefit from.

## Semantic Decomposition

| ID | Type | Content | Madrega |
|----|------|---------|---------|
| S1 | STRUCTURE | Three repetitions of "lo tevashel" → three distinct prohibitions | — |
| S2 | ISSUR | Issur bishul (cooking) | d'oraita |
| S3 | ISSUR | Issur achiila (eating) | d'oraita |
| S4 | ISSUR | Issur hanaah (benefit) | d'oraita |
| S5 | QUALIFICATION | D'oraita only applies "derech bishul" (cooking method — by fire/heat) | — |
| S6 | ISSUR | D'rabanan: forbidden in all methods (soaking, pickling, salting) | d'rabanan |
| S7 | HETER (Rema) | Non-d'oraita b"b → permitted for hanaah | — |

## Commentaries

### Tier 1

| Commentary | Location | Classification | Key Point |
|-----------|----------|---------------|-----------|
| Shach | sk 1 | CLARIFICATION | "Derech bishul" excludes kavush (pickling) and maliach (salting) — not normal cooking methods |
| Shach | sk 2 | CLARIFICATION | Non-d'oraita b"b permitted for hanaah (citing Tur, Rambam, Mechaber seif 3) |
| Taz | sk 1 | QUALIFICATION | Rashal disagrees about hanaah of non-d'oraita, but majority follows Rishonim/Acharonim permitting it |
| GRA | sk 1 | CLARIFICATION | Everything by fire is derech bishul; references Chullin 108a, 104b; excludes only kavush |

## Derivation Chain

```
Level 1: SA YD 87:1 — Three Torah prohibitions from three verse repetitions
Level 2: Tur YD 87 — Three Torah prohibitions: cooking, eating, benefit
Level 3: Rambam MA 9:1 — Basar bechalav: cooking, eating, benefit forbidden d'oraita; k'zayit measure; lashes
Level 4: Chullin 115b — School of R' Yishmael: three times "lo tevashel" = eating, benefit, cooking
Level 5: Kiddushin 57b:9 — Same teaching from school of R' Yishmael
Level 6: Torah — Shemot 23:19, Shemot 34:26, Devarim 14:21 ("לא תבשל גדי בחלב אמו")
```

**Chain terminus:** Torah (three verses)
**Chain depth:** 6 levels
**Chain status:** Complete

## Machloket

**Primary:** None — this is a universal ruling on beheima tehora + chalav beheima tehora.

**Minor (noted but not primary):** Rashal is stricter regarding hanaah of non-d'oraita mixtures (Taz sk 1 reports this). However, Taz concludes we follow the majority of Rishonim and Acharonim who permit it.

## Complexity Assessment

| Factor | Score (0-10) | Notes |
|--------|-------------|-------|
| Machloket | 1 | No primary dispute; minor Rashal note |
| Depth | 3 | Clear chain to Torah, well-established |
| Chain | 3 | 6 levels, all sources available |
| Cross-refs | 2 | References later seifim for chaya/of/dag |
| Novel predicates | 2 | derech_bishul concept; rest uses existing predicates |
| **Overall** | **3** | Straightforward universal ruling |

## Encoding Guidance

### Recommended Predicates
- `issur(bishul, M, d_oraita)` — for beheima+chalav derech bishul
- `issur(achiila, M, d_oraita)` — for beheima+chalav derech bishul
- `issur(hanaah, M, d_oraita)` — for beheima+chalav derech bishul
- `issur(bishul, M, d_rabanan)` — for beheima+chalav NOT derech bishul
- `issur(achiila, M, d_rabanan)` — for beheima+chalav NOT derech bishul
- `heter(hanaah, M)` — Rema: non-d'oraita permits hanaah

### World Scope
- **base** — The three d'oraita prohibitions (universal, no dispute)
- **rema** — heter(hanaah) for non-d'oraita mixtures

### Dependencies
- `dsl/corpus/yd_87/base.hll` — Mixture detection predicates (already exists)
- `dsl/worlds/mechaber.hll`, `dsl/worlds/rema.hll` — World definitions (already exist)

### Encoding Decisions
See `encoding-decisions-YD-87-1.yaml` for full decision records (4 decisions, all definitive).
