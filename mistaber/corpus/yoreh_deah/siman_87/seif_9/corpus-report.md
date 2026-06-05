# Corpus Report: SA Yoreh De'ah 87:9 — Chalav Keivah (Milk Found in the Stomach)

**Session:** yd_87-9  
**Date:** 2026-06-04  
**Encoder:** agent  
**Complexity:** 6/10  

---

## Primary Text

**Hebrew (SA YD 87:9):**
> חלב הנמצא בקיבה אינו חלב ומותר לבשל בו בשר אפילו בצלול שבה (טור בשם רי"ף ורמב"ם) ויש מי שאוסר (תוס' ורא"ש ור"ת ורשב"א ור"ן) (וכן נוהגין):

**English (Sefaria Community Translation):**
> Milk that was found in the stomach [of the animal] is not called milk, and it is permitted to cook meat in it, even in the liquidy part. And there are those that forbid it (Tosfos, Rosh, Rabbeinu Tam, Rashba and Ran) — and so is our custom.

---

## Subject Matter

This seif addresses the halachic status of **chalav keivah** — milk found naturally in the **keivah** (abomasum/fourth stomach, the rennet-producing organ) of a slaughtered kosher ruminant. The keivah contains residual milk from the animal's nursing, mixed with digestive enzymes.

The central question: does this milk count as halachic **chalav** for purposes of the basar bechalav prohibition?

---

## Semantic Decomposition

| ID | Type | Statement | Authority |
|----|------|-----------|-----------|
| s1 | CLASSIFICATION | Milk found in keivah is not [halachic] milk | Mechaber (Rif, Rambam) |
| s2 | HETER | Permitted to cook meat in it, even the liquid portion (tzalul) | Mechaber |
| s3 | ISSUR | There are those who forbid it | Tosafot, Rosh, Rabbenu Tam, Rashba, Ran |
| s4 | MINHAG | Such is our custom [to be stringent] | Rema |

---

## Three-Way Machloket

| Authority | Karosh (congealed) | Tzalul (liquid) | Source |
|-----------|-------------------|-----------------|--------|
| **Mechaber** (Rif, Rambam) | Mutar — not chalav (pirsha) | Mutar — not chalav (pirsha) | Tur b'shem Rif; MT Maachalot Asurot 9:15 |
| **Rema** (Rabbenu Tam, Rosh) | Mutar — not chalav | **Assur** — chalav mamash | Tur YD 87; Taz sk7; Rema gloss "vechen nohagim" |
| **Rashi / Maharshal** | **Assur** — chalav mamash | **Assur** — chalav mamash | Tur YD 87; Shach sk25; YSh ch.25 sk107 |

**Adopted l'halacha:** Mechaber for Sefardim; Rema/Rabbenu Tam for Ashkenazim.  
Rashi/Maharshal: minority view, noted as annotation only.

---

## Rationale for Mechaber's Leniency

**Rambam (MT Forbidden Foods 9:15):**
> "It is no longer considered as milk — it is considered as a waste product (פירשא), because it undergoes a change in the digestive system."

**Shach sk 24 explanation:**
> "It is not milk — it has left the category of food (יצא מתורת אוכל) and is considered excrement/waste (פרש וטנופת)."

The keivah milk has undergone digestive transformation rendering it legally non-food — outside the halachic category of chalav entirely.

---

## Derivation Chain

```
Torah: Shemot 23:19 (lo tevashel gedi b'chalev imo)
  ↓
Mishnah Chullin 8 (kol habasar — BB framework)
  ↓
Gemara Chullin 109b:9 (baraita: keivah bishul b'chalavah)
  ↓ [PENDING: Chullin 116a full sugya]
Rif on Chullin [PENDING] | Rashi | Rabbenu Tam
  ↓                           ↓          ↓
Rambam MT 9:15          both assur   karush mutar
(pirsha — mutar)                     tzalul assur
  ↓
Tur YD 87 (documents full 3-way machloket)
  ↓
Beit Yosef YD 87 (rules like Rif)
  ↓
SA YD 87:9 (Mechaber=Rif; Rema gloss=Rabbenu Tam)
  ↓
Shach sk24/25, Taz sk7, Aruch HaShulchan 87:38
[PENDING: Kaf HaChayim 87:74-75]
```

---

## Commentary Analysis

### Shach (Siftei Kohen)
- **sk 24** — CLARIFICATION: explains the "not milk" ruling via yatza mi-torat ochel (left the food category)
- **sk 25** — DISPUTE: documents the three-way machloket; confirms Rema follows Rabbenu Tam; notes Maharshal follows Rashi (both karush and tzalul assur)

### Taz (Turei Zahav)
- **sk 7** — CLARIFICATION: explicitly confirms Rema follows Rabbenu Tam (not Rashi); tzalul assur, karush mutar

### Aruch HaShulchan (YD 87:38)
- PRACTICAL: notes SA does not even cite Rashi's view; seif 10 adds conditions for processing (salting/soaking) that affect even the lenient Rif/Rambam position

### Pending
- **Kaf HaChayim sk 74-75** — Sefardi practical ruling [Sefaria SSE pending]

---

## Seif 10 Dependency

SA YD 87:10 (context for seif 9) adds conditions under which **even the lenient view** (Rif/Rambam) becomes forbidden:
- If keivah milk was **salted** inside the keivah (maliach k'roteiach) → forbidden for rennet use
- If keivah milk **soaked** for a day (kavush k'mevushal) → forbidden for rennet use

This will be encoded in a separate `seif_10.hll` and is flagged as an optional dependency.

---

## Encoding Decisions Summary

| ID | Type | Decision |
|----|------|----------|
| ED-87-9-001 | event_identification | is_chalav_keivah_mixture (presence in mixture) |
| ED-87-9-002 | feature_selection | Two subtypes: chalav_keivah_karush + chalav_keivah_tzalul |
| ED-87-9-003 | category_assignment | New food_category isolated from mixture_has_chalav (nasiyovei pattern) |
| ED-87-9-004 | boundary_case | Two positions: Mechaber + Rema/Rabbenu Tam; Rashi/Maharshal as annotation() |

---

## New Predicates Required

| Predicate | Arity | Description |
|-----------|-------|-------------|
| `chalav_keivah` | food_category | Base type — keivah milk substance |
| `chalav_keivah_karush` | food_category | Congealed keivah milk |
| `chalav_keivah_tzalul` | food_category | Liquid keivah milk |
| `mixture_has_chalav_keivah` | 1 | Detection: mixture contains any chalav_keivah |
| `is_chalav_keivah_mixture` | 1 | Beheima + any chalav_keivah |
| `is_chalav_keivah_tzalul_mixture` | 1 | Beheima + liquid chalav_keivah (for Rema issur) |

base.hll guard extension required: add `not food_type(F, chalav_keivah)` (and subtypes) to `mixture_has_chalav`.

---

## Pending Sources (Sefaria SSE Reconnection Required)

- [ ] Chullin 116a — full Gemara sugya (primary talmudic source)
- [ ] Rashi on Chullin 116a
- [ ] Tosafot on Chullin 116a
- [ ] Rif on Chullin (keivah section)
- [ ] Kaf HaChayim on SA YD 87:74-75

These must be fetched and logged via `log_source_fetch()` before the hll-encode phase.

---

## Gap Analysis

- **Missing predicates:** 6 new predicates (see table above)
- **World coverage:** mechaber + rema sufficient; no new worlds needed
- **base.hll guard:** requires extension (3 new `not food_type(F, X)` guards)
- **Dependencies:** seif_1.hll (BB framework), seif_8.hll (nasiyovei pattern template)
