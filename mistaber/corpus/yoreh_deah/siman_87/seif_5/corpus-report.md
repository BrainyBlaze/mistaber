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

---

## Source Chain Summary

```
Torah (Shemot 23:19 / 34:26)
  └→ Talmud Bavli Beitzah 6b (egg complete upon emergence)
  └→ Talmud Yerushalmi Beitzah 1:1
       └→ Rashba (gmurah = white + yolk)
            └→ Tur YD 87 (cites Rashba vs Rashi)
                 └→ SA YD 87:5 (follows Rashba) ← Rambam MT 9:5 (parallel)
                      ├→ Shach 87:9-12 (clarifications + lechatchila chumra)
                      ├→ Taz 87:6 (Maharashal's question; women's custom)
                      ├→ GRA 87:11 (concurs)
                      └→ Aruch HaShulchan 87:19 (confirms Rashba standard)
```

---

## Proposed HLL Predicate Structure (for Phase 2)

```hll
% New predicates needed
@sort(beitza, food, "Egg found inside slaughtered poultry")
@enum(egg_stage, [gmurah, yolk_only])

@declare(egg_stage, [beitza, egg_stage], hebrew="שלב_ביצה", english="Egg development stage")
@declare(egg_has_white, [beitza], hebrew="חלבון", english="Egg has white (chalbon)", cwa=true)
@declare(egg_has_yolk, [beitza], hebrew="חלמון", english="Egg has yolk (chalmon)", cwa=true)
@declare(is_beitza_of, [beitza], hebrew="ביצת_עוף", english="Egg found in slaughtered fowl", cwa=true)
@declare(is_embedded_beitza, [beitza], hebrew="מעורה_בגידים", english="Egg embedded in sinews", cwa=true)
@declare(eaten_beitza_alone, [beitza], hebrew="אכלם_בפני_עצמם", english="Egg eaten by itself (without dairy)", cwa=true)
@declare(gmurah, [beitza], hebrew="גמורה", english="Complete egg (Rashba: has both white and yolk)", derived=true)
@declare(beitza_qualifies_as_basar, [beitza], hebrew="ביצה_נחשבת_כבשר", english="Egg treated as basar for dairy prohibition purposes", derived=true)

% Derived predicates
gmurah(E) :- egg_has_white(E), egg_has_yolk(E), is_beitza_of(E).
beitza_qualifies_as_basar(E) :- is_beitza_of(E), not gmurah(E).

% Mixture detection helpers
is_gmurah_egg_mixture(M) :- mixture(M), contains(M, E), gmurah(E).
is_yolk_only_egg_mixture(M) :- mixture(M), contains(M, E), beitza_qualifies_as_basar(E).

% Rules (mechaber world)
asserts(mechaber, heter(achiila, M))            :- is_gmurah_egg_mixture(M).
asserts(mechaber, issur(achiila, M, d_rabbanan)) :- is_yolk_only_egg_mixture(M).
```

---

## Artifacts

- `corpus-report-YD-87-5.md` — this document
- `corpus-sources-YD-87-5.yaml` — full source list with roles
- `corpus-chain-YD-87-5.mermaid` — source provenance diagram
- `encoding-decisions-YD-87-5.yaml` — 4 formal encoding decisions
