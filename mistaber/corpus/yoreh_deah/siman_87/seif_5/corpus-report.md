# Corpus Report — SA Yoreh De'ah 87:5

**Topic:** Eggs found inside slaughtered poultry — status with dairy  
**Session:** yd_87-5  
**Date:** 2026-04-26  
**Complexity score:** 4/10

---

## Primary Text

**Hebrew (Ashlei Ravrevei, Lemberg 1888):**
> ביצים הנמצאים בעופות אם הם גמורות, דהיינו שיש להם חלבון וחלמון, אע"פ שהיא מעורה בגידים הרי זה גמורה ומותר לאכלה בחלב. אבל אם אין לה אלא חלמון, אסור לבשלם בחלב. אבל אם אכלם בפני עצמם מותר לאכול אחריהם גבינה או חלב.

**English:**
> Eggs found in poultry — if they are complete (i.e., they have both white and yolk), even though they are embedded in sinews, they are considered complete and it is permitted to eat them with milk. But if they have only a yolk, it is forbidden [to eat them after cooking] with milk. But if one ate them alone, it is permitted to eat cheese or milk afterward.

---

## Three Rules in YD 87:5

| Rule | Condition | Ruling | Madrega |
|------|-----------|--------|---------|
| R1 | Complete egg (white+yolk) + dairy | MUTAR — even if embedded in sinews | — (no prohibition) |
| R2 | Yolk-only egg + dairy | ASSUR | d'rabbanan |
| R3 | Yolk-only egg eaten alone → dairy | MUTAR afterward | — (no prohibition) |

---

## Key Halachic Analysis

### What makes an egg "complete" (גמורה)?
The SA follows the **Rashba's definition**: an egg is complete (גמורה) if and only if it has **both** white (חלבון) **and** yolk (חלמון). This explicitly rejects Rashi's more lenient position (yolk alone sufficient). Source: Aruch HaShulchan 87:19.

### Embedded in sinews (מעורה בגידים)
SA rules this does **not** affect the egg's permissibility for the basar-bechalav prohibition. The Shach (87:9) explains the reasoning: the poultry-milk prohibition is entirely rabbinic, and in rabbinic prohibitions the sages were lenient when each component is independently permitted. This contrasts with the aiver-min-hachai case in 86:4 where embedding does matter.

### "Forbidden to cook in milk" — language precision
The Shach (87:11) notes the SA's language «אסור לבשלם בחלב» is imprecise. The actual prohibition is **eating** the result — not the act of cooking. Even actual poultry flesh may be cooked with milk (SA 86:3); the rabbinic prohibition applies at the point of consumption (achiila). This is a critical modeling decision (ED-87-5-001).

### Level of prohibition for yolk-only + dairy
The entire poultry+dairy complex is **d'rabbanan** (SA 87:3). The yolk-only egg is treated as basar ha'of for this purpose (qualified by beitza_qualifies_as_basar), but it is not actual meat. There is no position raising this to d'oraita.

### No waiting period
After eating a yolk-only egg alone, one may immediately eat dairy (Rule R3). This confirms the egg's status, even when acting as basar, does not carry the waiting-period stringency of actual meat.

---

## Encoding Decisions Summary

| ID | Type | Confidence | Choice |
|----|------|-----------|--------|
| ED-87-5-001 | event_identification | definitive | issur(achiila) — eating egg+dairy, not the cooking |
| ED-87-5-002 | feature_selection | definitive | egg_stage + embedded_in_sinews + eaten_alone_first; beitza_qualifies_as_basar qualifier |
| ED-87-5-003 | category_assignment | definitive | d_rabbanan + beitza_qualifies_as_basar marker |
| ED-87-5-004 | boundary_case | definitive | gmurah iff has_white AND has_yolk (Rashba); embedding irrelevant to gmurah |

### Extension Decisions — Shach Minhag Layer (session 2026-05-24)

| ID | Type | Confidence | Choice |
|----|------|-----------|--------|
| ED-87-5-005 | feature_selection | definitive | egg_has_hard_shell(E) CWA predicate; absence = soft shell; two derived detector predicates |
| ED-87-5-006 | category_assignment | probable | Soft-shell gmurah egg + dairy → chumra(minhag_regional) (Ashkenazi minhag, not issur gamur) |
| ED-87-5-007 | boundary_case | definitive | Scope = is_beitza_of(E) only (Yaavetz); no new gate predicate needed |
| ED-87-5-008 | event_identification | definitive | Minhag rules encoded in rema.hll (for inheritance) AND shach.hll (documentation) |

---

## Source Chain Summary

```
Torah (Shemot 23:19 / 34:26)
  └→ Talmud Bavli Beitzah 6b (egg complete upon emergence)
  └→ Talmud Bavli Chullin 140b (Rashbam: soft-shell vs. hard-shell distinction)
  └→ Talmud Yerushalmi Beitzah 1:1
       └→ Rashba (gmurah = white + yolk)
            └→ Tur YD 87 (cites Rashba vs Rashi)
                 └→ SA YD 87:5 (follows Rashba) ← Rambam MT 9:5 (parallel)
                      ├→ Shach 87:9-12 (clarifications + soft-shell lechatchila minhag)
                      │    └← Rashbam Chullin 140b (Shach's source for soft-shell restriction)
                      ├→ Taz 87:6 (Maharashal's question; women's custom)
                      ├→ GRA 87:11 (concurs)
                      ├→ Aruch HaShulchan 87:19 (confirms Rashba standard)
                      └→ Pitchei Teshuva 87:12 (scope gate: Yaavetz I:102)
                           └→ Yaavetz I:102 (seif 5 = slaughtered-bird eggs only)
```

---

## HLL Predicate Structure (as encoded)

```hll
% Input predicates (CWA)
@declare(is_beitza_of, [food], ...)       % egg found inside slaughtered bird
@declare(egg_has_white, [food], ...)      % has developed white (chalbon)
@declare(egg_has_yolk, [food], ...)       % has developed yolk (chalmon)
@declare(is_embedded_beitza, [food], ...) % embedded in sinews (does not affect gmurah)
@declare(eaten_beitza_alone, [food], ...) % eaten without dairy
@declare(egg_has_hard_shell, [food], ...) % hard shell (absence = soft, CWA; ED-87-5-005)

% Derived predicates
@declare(gmurah, [food], ...)                         % white AND yolk (Rashba definition)
@declare(beitza_qualifies_as_basar, [food], ...)      % yolk-only → treated as basar ha'of
@declare(is_gmurah_egg_mixture, [mixture], ...)        % gmurah egg + dairy (any shell)
@declare(is_hard_shell_gmurah_egg_mixture, [mixture], ...) % hard-shell gmurah + dairy (ED-87-5-005)
@declare(is_soft_shell_gmurah_egg_mixture, [mixture], ...) % soft-shell gmurah + dairy (ED-87-5-005)
@declare(is_non_gmurah_egg_mixture, [mixture], ...)   % yolk-only egg + dairy
@declare(no_basar_waiting_restriction, [food], ...)   % eaten alone → no meat-meal wait

% Normative rules — mechaber world
asserts(mechaber, heter(achiila, M))             :- is_gmurah_egg_mixture(M).         % R1
asserts(mechaber, issur(achiila, M, d_rabanan))  :- is_non_gmurah_egg_mixture(M).     % R2
asserts(mechaber, heter(achiila, E))             :- no_basar_waiting_restriction(E).  % R3

% Minhag layer — rema world (Shach 87:10; propagates to ashk_ah/ashk_mb/levush)
asserts(rema, heter(achiila, M))                       :- is_hard_shell_gmurah_egg_mixture(M).
asserts(rema, chumra(achiila, M, minhag_regional))     :- is_soft_shell_gmurah_egg_mixture(M).
```

---

## Artifacts

- `corpus-report-YD-87-5.md` — this document
- `corpus-sources-YD-87-5.yaml` — full source list with roles
- `corpus-chain-YD-87-5.mermaid` — source provenance diagram
- `encoding-decisions-YD-87-5.yaml` — 4 formal encoding decisions
