# Corpus Report — Shulchan Arukh, Yoreh De'ah 87:2

**Topic:** Scope expansion of "kid" and "mother's milk" in the basar bechalav prohibition
**Session:** 687d3b39-20f1-487b-afec-b18588f75241
**Date:** 2026-04-14
**Complexity:** 4/10 (moderate — no machloket, clean derivation, but requires meta-modeling)

## 1. Primary Text

**Hebrew (Ashlei Ravrevei, Lemberg 1888):**
> גדי לאו דוקא דהוא הדין שור שה ועז ולא שנא בחלב אם לא שנא בחלב אחרת אלא שדבר הכתוב בהווה:

**English (Sefaria Community Translation):**
> [The word] "kid" is not specific, it is the same rule with ox, sheep and goat. There is no difference if it is the milk of the mother, or of another [domesticated] animal. Rather, the verse refers to the common case.

## 2. Semantic Decomposition

The seif contains three atomic claims:

| ID  | Type                    | Content                                                                 |
|-----|-------------------------|-------------------------------------------------------------------------|
| s1  | DEFINITIONAL_EXPANSION  | "גדי" is non-specific → extends to `beheima` ∈ {cow (שור), sheep (שה), goat (עז)}. |
| s2  | DEFINITIONAL_EXPANSION  | "חלב אמו" is non-specific → extends to any chalav (not only same animal's mother). |
| s3  | HERMENEUTIC_PRINCIPLE   | "דבר הכתוב בהווה" — Torah speaks of the common case; justifies (s1) and (s2). |

## 3. Derivation Chain

```
Torah (Shemot 23:19, 34:26, Devarim 14:21)
  └─ לא תבשל גדי בחלב אמו
       │
       ▼
Mishnah Chullin 8:1 — "כל הבשר אסור לבשל בחלב, חוץ מבשר דגים וחגבים"
       │
       ▼
Gemara Chullin 113b:2 (meat expansion)
  └─ "כל מקום שנאמר גדי סתם אפילו פרה ורחל במשמע"
     (proof: Bereishit 27:16 "גדיי העזים" — needs qualifier → unqualified "גדי" is broader)
Gemara Chullin 114a (milk expansion — cited by Beur HaGra on SA YD 87:4)
       │
       ▼
Rambam, Hilchot Maachalot Asurot 9:3
  └─ "וגדי הוא כולל ולד השור ולד השה ולד העז... ולא נאמר גדי בחלב אמו
      אלא שדיבר הכתוב בהווה"
       │
       ▼
Tur, Yoreh De'ah 87 (intro)
  └─ "וגדי לאו דוקא דהוא הדין נמי שור שה ועז ולא שנא בחלב אמו ולא שנא
      בחלב אחרת אלא שדבר הכתוב בהווה"
       │
       ▼
Shulchan Arukh, Yoreh De'ah 87:2 ← THIS SEIF
```

Chain is complete and reaches Torah. See `corpus-chain-YD-87-2.mermaid`.

## 4. Commentary Layer

### TIER 1 (fetched)

| Commentator                  | Relation to 87:2                     | Summary                                                                                       |
|------------------------------|--------------------------------------|-----------------------------------------------------------------------------------------------|
| **Be'er HaGolah** (inline)   | Cites source for `גדי לאו דוקא`      | "משנה וגמ' שם דף קי\"ג" → Chullin 113                                                         |
| **Beur HaGra** (inline)      | Cites source for `ולא שנא`           | "ול\"ש כו'. קי\"ד א'" → Chullin 114a                                                          |
| **Siftei Kohen (Shach) sk 1**| On seif **87:1** (not 87:2)          | Discusses bishul vs. kavush/maliach (Torah vs. rabbinic modalities).                          |
| **Siftei Kohen (Shach) sk 2**| On seif **87:3** (not 87:2)          | "כל בשר בחלב...מותר בהנאה" — chicken+milk is d'rabanan, permitted for benefit.                |
| **Turei Zahav (Taz) sk 1**   | On seif **87:1** (not 87:2)          | Rashal vs. Rambam/Mordechai on whether hanaah permitted d'rabanan.                            |
| **Turei Zahav (Taz) sk 2**   | On seif **87:3** (not 87:2)          | "מותרים בבישול ובהנאה" — clarifies scope of permitted-benefit clause.                         |
| **Rema**                     | *No gloss on 87:2*                   | Universal agreement on scope expansion.                                                       |

**Note on commentary numbering:** Shach sk N and Taz sk N are ordered by their own internal lemmas, not by SA seif. The actual commentary bearing on 87:2 comes from the **inline Beur HaGra and Be'er HaGolah markers** in the printed text, both of which simply cite the Talmudic sources.

## 5. Machloket

**None.** SA YD 87:2 is universally accepted. The hermeneutic principle דבר הכתוב בהווה is standard methodology and the scope expansion is Gemara-sourced (Chullin 113b/114a). No Rishon or Acharon disputes it.

## 6. Cross-Seif Dependencies

| Seif         | Relation                                                                                        |
|--------------|--------------------------------------------------------------------------------------------------|
| **YD:87:1**  | *Required.* 87:2 presupposes the three-way BB prohibition (bishul/achiila/hanaah) of 87:1 and scopes it. |
| **YD:87:3**  | *Optional/boundary.* 87:2 sets the d_oraita frontier; 87:3 handles d_rabanan extensions (chaya, of, tamei). |

## 7. Encoding Decisions (4 types, all definitive)

See `encoding-decisions-YD-87-2.yaml` for full records. Summary:

1. **ED-87-2-001 (event_identification):** Model as meta-rule scope-expansion (declarative facts), not as new issur asserts().
2. **ED-87-2-002 (feature_selection):** Include `beheima_species` enum {cow, sheep, goat} + `chalav_source_independent` fact + `hermeneutic_principle` metadata. Exclude age/offspring modeling.
3. **ED-87-2-003 (category_assignment):** Definitional rule — no madrega on new atoms; existing 87:1 d_oraita atoms inherit the widened scope.
4. **ED-87-2-004 (boundary_case):** INCLUDED: kosher beheima × any kosher beheima chalav; EXCLUDED: chaya/of (→ 87:3), tamei milk (→ not BB d_oraita), mother-relation (not required).

## 8. Gap Analysis

### Predicates needed (to be introduced in Phase 2)

| Predicate                                      | Purpose                                                                   |
|------------------------------------------------|---------------------------------------------------------------------------|
| `beheima_species/1`                            | Enumerate {cow, sheep, goat} — formalizes Torah expansion of "גדי"        |
| `chalav_source_unrestricted/1`                 | Declare that chalav does not require species-match or mother-relation     |
| `hermeneutic_principle/1`                      | Metadata: `dibber_hakatuv_bahoveh` applied here                          |

All existing base-siman predicates (`mixture_has_basar/2`, `is_beheima_chalav_mixture/1`, etc.) are reused unchanged.

### Worlds coverage
- `base` — sufficient (definitional facts are world-independent)
- `mechaber` — the seif's scope; no Rema gloss, so no other world needed

No prerequisite gaps: `yd_87/base.hll` already defines the beheima category and d_oraita classification.

## 9. Complexity Assessment

| Factor                 | Score (0-10) | Notes                                                    |
|------------------------|:------------:|----------------------------------------------------------|
| Machloket              | 0            | None                                                     |
| Derivation depth       | 6            | Torah → Mishnah → Gemara → Rambam → Tur → SA             |
| Chain length           | 5            | 5 levels                                                 |
| Cross-references       | 4            | Depends on 87:1; bounds 87:3                             |
| Novel predicates       | 3            | 3 new predicates needed                                  |
| **Overall**            | **4/10**     | Moderate — clean but meta-level encoding                 |

## 10. Artifacts Checklist

- [x] `corpus-report-YD-87-2.md` (this file)
- [x] `corpus-sources-YD-87-2.yaml`
- [x] `corpus-chain-YD-87-2.mermaid`
- [x] `encoding-decisions-YD-87-2.yaml` (4 decisions, all 4 types)

## 11. Ready for Review

All Sefaria fetches logged; all dashboard state calls made; all four encoding decisions elicited and documented. Awaiting human approval to proceed to Phase 2 (hll-encode).
