# Corpus Report — YD 87:7
**Session:** yd_87-7 | **Date:** 2026-04-30 | **Complexity:** 6/10

## Primary Text (Mechaber, SA 87:7)

> **המבשל שליל בחלב חייב וכן האוכלו. אבל המבשל שליא או עור וגידים ועצמות ועיקרי קרנים וטלפים הרכים פטור וכן האוכלם פטור**

One who cooks a **שליל (fetus)** with milk is liable (חייב — d'oraita for both cooking and eating). One who cooks a **שליא (placenta), skin, sinews, bones, roots of horns, or soft hooves** is exempt (פטור — no d'oraita liability). No Rema gloss.

---

## Halachic Structure

### Tier 1 — D'oraita: שליל (Fetus)

Source: Chullin 113b — Shmuel's drasha: **«גדי — לרבות את השליל»**  
The third occurrence of "gedi" (Devarim 14:21) *includes* the fetus as subject to the prohibition.

**Rambam MA 9:7** (source of SA): "המבשל שליל בחלב חייב וכן האוכלו" — liable for both bishul and achila.

**Arukh HaShulchan §28** adds: **בן פקועה** (live fetus found in slaughtered mother, which requires no shechita) is also d'oraita per AH (citing Nodeh BiYehuda Tinyana §36). Opposing view: like chalav shchuta (exempt). Machloket.

### Tier 2 — D'rabanan: Exempt Parts

Source: Chullin 113b — **«גדי — להוציא את השיליא»** — "gedi" *excludes* the placenta (and by extension all listed parts).  
Rambam MA 4:18: these parts "אינן ראויין לאכילה" — not considered "basar" for halachic purposes.

**Shach §22:**
> «פטור וכן האוכלם כו'. ה"נ איסורא מיהא איכא»

Patur from d'oraita, but issur d'rabanan remains for both cooking AND eating. Ba'er Hetev 87:19 confirms. This applies to **all items in the list**, including hard bones (Pri Megadim) — no distinction between soft and hard for the d'rabanan prohibition.

**Hanaah:** Mutar — Rema YD 87:1: "כל בשר בחלב שאינו אסור מן התורה מותר בהנאה".

---

## Boundary Cases

### B1 — Special Skins (עורותיהן כבשרן) — Safek D'oraita

**Rambam MA 4:21** lists three skins that are "like meat" d'oraita for eating:
- עור השליל (skin of fetus)
- עור שתחת האליה (skin under the tail-fat)
- עור בית הבושת (skin of the private area)

**Pri Megadim SD 87:22:2:**
> «יש להסתפק באותן שעורותיהן כבשרן... ה"ה לענין בב"ח אפשר שאסור באכילה ובהנאה»

**Pitchei Teshuva §15:** confirms same safek.

**Arukh HaShulchan §29:**
> «ונראה לענין עור באותן שעורותיהן כבשרן... גם לענין בב"ח יש לדונם כבשר, וצ"ע»

**Encoding:** `is_special_skin(F)` → `is_special_skin_chalav_mixture(M)` → `safek_issur(achiila, M, d_oraita)` + `safek_issur(hanaah, M, d_oraita)`.

### B2 — Hard Bones — D'rabanan (No Distinction)

**Pri Megadim SD 87:22:1:**
> «כאן משמע דעצמות הקשים נמי אוסרין בב"ח מדרבנן»

**Arukh HaShulchan §29:** explicitly: «ואפילו עצמות קשים וגידים קשים [עיין פמ"ג סקכ"ב]»

**Encoding:** All bones (`food_part_type(F, atzamot)`) → d'rabanan, regardless of hardness.

### B3 — Hollow Bone with Marrow — Safek D'oraita (Conditional)

**Arukh HaShulchan §29:** «מוח שבעצמות הוה כבשר ממש» — marrow = full basar = d'oraita.

If hollow bone cooked in dairy dish: safek whether marrow dissolved.
- AH: if this bone type **usually** has marrow → safek d'oraita l'chumra
- AH: if not → lo machzikinun issura = mutar (bedieved)
- Minchat Yaakov (responsa §16): machmir
- Belei Yosef (responsa §99): meikel (lo machzikinun)
- Pri Megadim: sides with M"Y

**Encoding:** `is_hollow_bone(B)` (CWA marker, required) + `usually_has_marrow(F)` → `is_hollow_bone_mixture(M)` → `is_marrow_safek_doraita(M)` → `safek_issur(achiila, M, d_oraita)`. Note: `is_hollow_bone(B)` must be explicitly asserted — only עצם חלול enters hollow-bone reasoning (solid bones do not trigger this path).

### B3a — Explicit Moach as Food Entity — Direct D'oraita (ED-87-7-005)

AH 87:29: «מוח שבעצמות הוה כבשר ממש» — when moach is present as an explicit food entity (not via hollow bone safek), it is basar mamash = d'oraita without safek.

Two encoding paths:
1. **Explicit moach** (`food_part_type(F, moach)`) → `is_moach(F)` → `food_type(F, beheima)` → `is_beheima_chalav_mixture` → d'oraita (no safek)
2. **Hollow bone** (`food_part_type(F, atzamot)` + `usually_has_marrow(F)`) → `is_marrow_safek_doraita(M)` → safek d'oraita l'chumra

**Encoding:** `food_part_type(F, moach)` → `is_moach(F)` + `is_basar_for_bb(F)` + `food_type(F, beheima)`. Then standard `is_beheima_chalav_mixture` rule fires. *(Added during validate phase.)*

### B4 — Bone Hardness: Bitul/Shishim Distinction (ED-87-7-006)

**Arukh HaShulchan §29:**
> «דמשום העצם בלבד אם היא קשה נראה דאין צריך שישים בדיעבד, ובעצם רך נראה דצריך שישים»

Both hard and soft bones have **d'rabanan issur** (no distinction in issur level). But AH distinguishes for **bitul (shishim)**:
- **Soft bone (רך)** + chalav → requires 60× bitul bedieved
- **Hard bone (קשה)** + chalav → does NOT require shishim bedieved

SA 87:7 does not address bitul. This is AH's own ruling («כן נראה לי»). Encoded in ashk_ah world only.

**Encoding:** `bone_texture(F, rakhim)` → `mixture_has_soft_bone(M)` → `asserts(ashk_ah, requires_shishim_bitul(M))`. CWA: undeclared bone_texture → no shishim asserted. *(Added during review phase.)*

---

## Encoding Decisions Summary

| ID | Type | Decision | Confidence |
|----|------|----------|------------|
| ED-87-7-001 | event_identification | shlil inherits beheima; `food_type(F,beheima)+is_shlil(F)` | definitive |
| ED-87-7-002 | feature_selection | `is_basar_for_bb(F)` from Chullin 113b | definitive |
| ED-87-7-003 | category_assignment | `non_basar_behema_part` + d_rabanan (Shach §22) | definitive |
| ED-87-7-004a | boundary_case | בן פקועה = d'oraita in AH world (machloket) | debatable |
| ED-87-7-004b | boundary_case | special skins = safek_doraita (tzarich iyun) | debatable |
| ED-87-7-004c | boundary_case | hollow bone + usually_has_marrow = safek_doraita | probable |
| ED-87-7-005 | feature_selection | moach = food_part_type; beheima path (direct d'oraita, no safek) | definitive |
| ED-87-7-006 | boundary_case | bone_texture (kashim/rakhim) → requires_shishim_bitul in ashk_ah (AH §29) | probable |

---

## Source Chain Summary

| Source | Role | Fetched |
|--------|------|---------|
| SA YD 87 (full siman, Hebrew) | primary_text | ✓ |
| Siftei Kohen YD 87:22 | commentary | ✓ |
| Peri Megadim SD 87:22:1-3 | commentary | ✓ |
| Pitchei Teshuva YD 87:15 | commentary | ✓ |
| Arukh HaShulchan YD 87:28-29 | commentary | ✓ |
| Chullin 113b:5-7 | talmudic_source | ✓ |
| Mishneh Torah MA 9:7 | rishon | ✓ |
| Rambam MA 4:21 (special skins) | rishon | ✓ |
