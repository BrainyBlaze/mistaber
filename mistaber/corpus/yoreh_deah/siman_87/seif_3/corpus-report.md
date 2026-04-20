# Corpus Preparation Report — YD 87:3

**Reference:** Shulchan Arukh, Yoreh De'ah 87:3 (Basar Bechalav — scope, species, and maras-ayin)
**Date:** 2026-04-15
**Complexity:** 7/10

## 1. Primary Text

**Hebrew (Ashlei Ravrevei, Lemberg 1888):**

> אינו נוהג אלא בבשר בהמה טהורה בחלב בהמה טהורה. אבל בשר טהורה בחלב טמאה או בשר טמאה בחלב טהורה מותרים בבישול ובהנאה. ובשר חיה ועוף אפילו בחלב טהורה מותר בבישול ובהנאה ואף באכילה אינו אסור אלא מדרבנן. אבל דגים וחגבים אין בהם איסור אפילו מדרבנן.
>
> **הגה:** ונהגו לעשות חלב משקדים ומניחים בה בשר עוף הואיל ואינו רק מדרבנן אבל בשר בהמה יש להניח אצל החלב שקדים משום מראית העין כמו שנתבאר לעיל סי' ס"ו לענין דם.

**Translation (paraphrased):** The Torah prohibition applies only to kosher-beheima meat + kosher-beheima milk. Kosher+non-kosher cross mixtures are permitted in cooking and benefit (achiila still forbidden as tamei per se). Chaya/of with kosher milk — permitted in cooking/benefit, achiila only d'rabbanan. Fish and locusts — no prohibition at all. **Rema:** Custom to put poultry in almond-milk (only d'rabbanan) — no marker needed. But beheima-meat in almond-milk requires visible almonds as maras-ayin marker (cf. YD 66).

## 2. Semantic Decomposition

Six atomic statements: `s1` scope-limitation (d'oraita narrowed to beheima+beheima), `s2` tamei-tahor heter, `s3` chaya/of d'rabbanan achiila, `s4` dag/chagav full heter, `s5` Rema almond-milk + chicken (no marker), `s6` Rema almond-milk + beheima (marker required).

## 3. Derivation Chain (Complete to Torah)

```
Torah (Shemot 23:19, 34:26, Devarim 14:21) — 3 verses → 3 issurim (bishul, achiila, hanaah)
      ↓
Mishna Chullin 8:1 (103b:16) — "all meat forbidden to cook in milk, except fish/locusts"
      ↓
Gemara Chullin 104a:7 (Rav Ashi) — "some d'oraita, some d'rabbanan"
      ↓
Rambam MA 9:3-5: (9:3) beheima-beheima d'oraita; tamei-tahor mutar fully
                 (9:4) chaya/of d'rabbanan gezera
                 (9:5) dag/chagav + eggs found in shchita — mutar
      ↓
Tur YD 87 + Beit Yosef commentary (BY resolves nisuach)
      ↓
SA YD 87:3 (Mechaber) + Rema gloss
```

**Chain depth: 6 levels. Complete to Torah.**

## 4. Commentary Layer

### TIER 1 (core)

| Commentary | Classification | Key contribution |
|---|---|---|
| **Shach 87:3:1** | QUALIFICATION | Decisively rejects Bach's claim that tamei+tahor triggers d'rabbanan BB. Aligns Mechaber with Beit Yosef/Rambam/Rashi/Ran. |
| **Taz 87:3** | TEXTUAL_CORRECTION | Identifies scribal error in BY: "fish+dairy sakana" is corruption of "fish+MEAT sakana" (OC 173). Removes any fish+dairy sakana claim. |
| **Pitchei Teshuva 87:5** | EXTENSION (peripheral) | Liver-in-butter (MaharMS) — belongs to 87:5, not 87:3. |

### TIER 2 (contextualizing)

| Commentary | Classification | Key contribution |
|---|---|---|
| **Baer Hetev 87:3** | CLARIFICATION | Popular summary of Shach-vs-Bach dispute; aligns with Shach+Taz. |
| **Ben Ish Hai Behaalotcha 5:1** | EXTENSION (chumra) | Sefardi: nevela/terefa of kosher beheima → still basar beheima for BB; AND maras-ayin chumra forbids tamei+tahor cooking l'chatchila (exception: refua). |
| **Arukh HaShulchan 87:8** | CLARIFICATION | Reaffirms d'rabbanan-BB permits hanaah even via malicha/kevisha. |

## 5. Machloket Identified

- **M1 — tamei+tahor has d'rabbanan BB layer?**
  - (a) **Mechaber/Shach/Taz/Baer Hetev:** NO — forbidden only as tamei.
  - (b) Bach/Perisha: YES — nafka mina for chanan (siman 92) and chatichah hareuyah (siman 110).
  - **Canonical:** (a). Bach encoded as interpretation layer.
- **M2 — fish+dairy sakana?**
  - (a) **Mechaber/Taz/Shach/AH:** NO, fully permitted — BY text is a scribal error.
  - (b) Some acharonim: YES, caution.
  - **Canonical:** (a). Taz's textual correction is authoritative.
- **M3 — nevela/terefa counts as basar beheima for BB?**
  - (a) Ben Ish Hai: YES, and tamei+tahor cooking requires maras ayin l'chatchila.
  - (b) Plain Mechaber: silent.
  - **Resolution:** (a) as Sefardi chumra layer.

## 6. Encoding Decisions (Phase H)

All four decision types completed (see `encoding-decisions-YD-87-3.yaml`):

1. **ED-87-3-001 Event Identification:** Mixture-centric predicates (matches existing yd_87/base.hll).
2. **ED-87-3-002 Feature Selection:** species × kashrut_status × action_type. Nevela/terefa and almond-milk substance — interpretation layers.
3. **ED-87-3-003 Category Assignment:** Mechaber canonical; Bach and Ben-Ish-Hai as layered interpretations; Rema's almond-milk rule in rema world.
4. **ED-87-3-004 Boundary Cases:** beheima={ox,sheep,goat} per Rambam 9:3; chaya=kosher wild; of=kosher poultry; dag and chagav identical (mutar fully); almond-milk is parve substance (not chalav); nevela kosher beheima still counts as basar beheima under Ben Ish Hai chumra layer.

## 7. Ontology Gaps

| Predicate | Status | Action |
|---|---|---|
| `substance(almond)` | extend base | Add fact + food_type mapping |
| `requires_maras_ayin_marker/2` | NEW | Declare with `@declare` for Rema rule |
| `substitute_chalav_substance/1` | NEW | Flag for substance resembling milk (almond, oat, soy…) |
| `bach` world / interpretations/bach.hll | NEW (optional) | For M1 chumra layer |

## 8. Dependencies

- **Required:** `yd_87/base.hll` (already in repo).
- **Optional upstream:** YD 66 (blood/maras-ayin precedent — Rema cross-ref), YD 92 (chanan — M1 nafka mina), OC 173 (fish+meat sakana — Taz's correction).

## 9. Open Questions for Phase 2

- **Scoping of Bach chumra:** Ship in initial HLL or defer to a dedicated pass?
- **Imitation-milk taxonomy:** Do we model coconut/soy/oat alongside almond as generic `non_chalav_milk_analog`, or keep almond as the canonical placeholder?
- **Maras-ayin in engine:** Should `requires_maras_ayin_marker` be a *warning* atom (heter still holds) or a *constraint* (heter conditional on marker present)?

## 10. Artifacts

- `corpus-report-YD-87-3.md` (this file)
- `corpus-sources-YD-87-3.yaml`
- `corpus-chain-YD-87-3.mermaid`
- `encoding-decisions-YD-87-3.yaml`
