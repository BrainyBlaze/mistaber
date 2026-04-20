# Review Package: YD 87:1 — Basar Bechalav Core Prohibition

## Executive Summary

**Reference:** Yoreh Deah 87:1
**Topic:** Three Torah prohibitions of meat and milk (cooking, eating, benefit)

| Metric | Value |
|--------|-------|
| Rules Encoded | 9 (6 d'oraita + 3 d'rabanan) |
| Worlds Covered | base, mechaber, rema, ashk_mb |
| Machloket Count | 0 (universal ruling) |
| Complexity Score | 3/10 |
| New Predicates | 6 |
| New Sorts | 1 (cooking_method_type) |

### Status
- Corpus Preparation: Approved
- HLL Encoding: Approved
- Validation: Approved (7/7 tests, 713/714 regression)

## Source Verification

### Original Hebrew Text
> כתוב בתורה לא תבשל גדי בחלב אמו ג' פעמים — אחד לאיסור בישול, ואחד לאיסור אכילה, ואחד לאיסור הנאה. והוציא אכילה בלשון בישול לומר שאינו אסור מן התורה אלא דרך בישול, אבל מדרבנן אסור בכל ענין.

### Rema Gloss
> כל בשר בחלב שאינו אסור מן התורה מותר בהנאה

### Translation (Sefaria Community)
> It is written in the Torah: "you will not cook a kid in the milk of its mother" three times; once for the prohibition of cooking, once for the prohibition of eating, and once for the prohibition of receiving benefit. The prohibition of eating is presented in the language of cooking, to say that there is no prohibition from the Torah unless it is in a manner of cooking, but rabbinically it is forbidden in every way. **GLOSS:** All meat and milk mixtures that are not forbidden from the Torah are permitted to benefit from.

### Derivation Chain
SA YD 87:1 → Tur YD 87 → Rambam MA 9:1 → Chullin 115b / Kiddushin 57b → Torah (Shemot 23:19, 34:26; Devarim 14:21)

### Commentary Summary
- **Shach sk 1:** derech bishul excludes kavush and maliach
- **Taz sk 1:** Rashal stricter on hanaah; we follow majority
- **GRA sk 1:** everything by fire = derech bishul

## Encoding Review

### D'oraita Rules (mechaber.hll / rema.hll / ashk_mb.hll)
```hll
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M),
    is_derech_bishul(M).          % ← derech bishul condition

asserts(mechaber, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M),
    is_derech_bishul(M).

asserts(mechaber, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M),
    is_derech_bishul(M).
```

### D'rabanan Rules (seif_1.hll)
```hll
asserts(base, issur(achiila, M, d_rabanan)) :- bb_derabanan_method(M).
asserts(base, issur(bishul, M, d_rabanan)) :- bb_derabanan_method(M).
asserts(base, issur(hanaah, M, d_rabanan)) :- bb_derabanan_method(M).
```

### Default Cooking Method
```hll
% Default: if no cooking method specified, assume derech bishul
is_derech_bishul(M) :-
    is_beheima_chalav_mixture(M),
    not has_cooking_method(M).
```

### Rema Heter Hanaah
```hll
asserts(rema, heter(hanaah, M)) :- basar_chalav_madrega(M, d_rabanan).
```

## Validation Evidence

| Category | Passed | Failed | Total |
|----------|--------|--------|-------|
| Positive Tests | 4 | 0 | 4 |
| Negative Tests | 3 | 0 | 3 |
| Regression | 713 | 1 (pre-existing) | 714 |

## Encoding Decisions Review

| ID | Type | Choice | Confidence | Status |
|----|------|--------|------------|--------|
| ED-87-1-001 | event_identification | Triple prohibition (3 separate rules) | definitive | Approved |
| ED-87-1-002 | feature_selection | food_type + cooking_method + mixture | definitive | Approved |
| ED-87-1-003 | category_assignment | Two-level d'oraita/d'rabanan | definitive | Approved |
| ED-87-1-004 | boundary_case | Per Shach/GRA commentary | definitive | Approved |

## Halachic Accuracy Checklist — ALL VERIFIED
## Technical Accuracy Checklist — ALL VERIFIED
## Makor Chain Verification — ALL VERIFIED

## Reviewer Approval
- Reviewed: 2026-03-29
- Status: Approved for commit
