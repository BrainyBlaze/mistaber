# Validation Report — corpus-prep
**Session:** yd_87-6  
**Phase:** corpus-prep  
**Date:** 2026-04-27 (revised 2026-04-28 — ArHaSh §87:25/26 + Maggid Mishneh additions)  
**Validator:** manual (encoding-validator agent unavailable)

---

## Result

```
passed: true
```

---

## Checklist

### 1. Four decision types present ✅ (five total — ED-87-6-005 added during validate)
| ID | Type | Present |
|----|------|---------|
| ED-87-6-001 | event_identification | ✅ |
| ED-87-6-002 | feature_selection | ✅ |
| ED-87-6-003 | category_assignment | ✅ (revised Rev 3 — safek Torah correction) |
| ED-87-6-004 | boundary_case | ✅ |
| ED-87-6-005 | category_assignment (ashk_ah) | ✅ (added during validate; back-logged to corpus-prep) |

### 2. Notes ≥5 ✅
Total notes logged: **18** (5 initial + 4 decision confirmations + 3 Shach revisions + boundary alert + 3 GRA fetches + 2 critical corrections: ArHaSh §87:25 + Maggid Mishneh/dam analysis)

### 3. Every Sefaria ref logged ✅
| Reference | Tool | Logged |
|-----------|------|--------|
| Shulchan Arukh, Yoreh De'ah 87:6 | get_text | ✅ |
| Shulchan Arukh, Yoreh De'ah 87:6 | get_links_between_texts | ✅ |
| Shulchan Arukh, Yoreh De'ah 87:7 | get_text | ✅ |
| Shulchan Arukh, Yoreh De'ah 87:8 | get_text | ✅ |
| Chullin 113b | get_text | ✅ |
| Chullin 114a | get_text | ✅ |
| Mishneh Torah, Forbidden Foods 9:6 | get_text | ✅ |
| Maggid Mishneh on Mishneh Torah, Forbidden Foods 9:6 | get_text | ✅ |
| Arukh HaShulchan, Yoreh De'ah 87:25 | get_text | ✅ |
| Arukh HaShulchan, Yoreh De'ah 87:26 | get_text | ✅ |
| Arukh HaShulchan, Yoreh De'ah 87:30 | get_text | ✅ |
| Siftei Kohen YD 87:13 | get_text | ✅ |
| Siftei Kohen YD 87:14 | get_text | ✅ |
| Siftei Kohen YD 87:15 | get_text | ✅ |
| Siftei Kohen YD 87:16 | get_text | ✅ |
| Siftei Kohen YD 87:17 | get_text | ✅ |
| Siftei Kohen YD 87:18 | get_text | ✅ |
| Siftei Kohen YD 87:19 | get_text | ✅ |
| Siftei Kohen YD 87:20 | get_text | ✅ |
| Beur HaGra YD 87:13 | get_text | ✅ |
| Beur HaGra YD 87:14 | get_text | ✅ |
| Beur HaGra YD 87:15 | get_text | ✅ |
| Beur HaGra YD 87:16 | get_text | ✅ |
| Beur HaGra YD 87:17 | get_text | ✅ |
| Beur HaGra YD 87:18 | get_text | ✅ |
| Beur HaGra YD 87:19 | get_text | ✅ |

Total: **26 source fetches**

### 4. hll_cross_reference fields in all decisions ✅
All five decisions include `hll_cross_reference` pointing to predicates and `@encoding_note` IDs.

### 5. Complexity and dependencies updated ✅
- complexity_score: 4/5 with factor breakdown
- Required dependencies updated: Maggid Mishneh + ArHaSh §87:25/26 added

### 6. Artifacts present ✅
| Artifact | Present |
|----------|---------|
| corpus-report-YD-87-6.md | ✅ (revised 2026-04-28) |
| corpus-sources-YD-87-6.yaml | ✅ (revised — Maggid Mishneh + ArHaSh added) |
| corpus-chain-YD-87-6.mermaid | ✅ (revised — Maggid Mishneh + Gra + Yerushalmi nodes) |
| encoding-decisions-YD-87-6.yaml | ✅ (Rev 3 — safek Torah correction + ED-87-6-005) |

---

## Findings Summary

**Initial pass (2026-04-27):** Three refinements from Shach §13–21 analysis:

1. **ED-87-6-002 revised**: `chalav_zachar` split into `chalav_zachar_behema` (derabanan) and `chalav_zachar_adam` (heter). Shach §16 reconciliation in interpretations layer.
2. **ED-87-6-004 refined**: `mix_wash_waters` chumra conditioned on hot_rinse (Shach §19).
3. **ED-87-6-004 annotated**: `head_wash_vessel` — Shach §20 permits outright.

**Revision 2026-04-28:** Three critical corrections from Maggid Mishneh + ArHaSh analysis:

4. **ED-87-6-003 corrected (Level 4)**: Maggid Mishneh on Rambam 9:6 comment 1 establishes smoked + thermal = **safek Torah** (beit d'lo ifshita Yerushalmi Nedarim 6), not derabanan. Shach §13 patur-aval-assur principle applies to the other cases (mei chalav / meitah / zachar / dam), not to smoked/thermal. Corrected from derabanan → d_oraita (safek l'chumra). Hanaah also assur (safek extends fully).

5. **ED-87-6-003 corrected (dam+milk)**: Maggid Mishneh comment 2 — the "patur aval assur" for dam is the eating prohibition from **issur dam d'oraita**, NOT from basar bechalav. Dam ≠ basar in gedi derivation (Chullin 113b). No basar bechalav bishul issur. Hanaah mutar (blood has no hanaah issur). Shach §15 holds derabanan — machloket with mechaber/Rambam.

6. **ED-87-6-005 added**: ArHaSh §87:25 encodes as ashk_ah world rules: safek Torah per Yerushalmi Nedarim 6:1 → d_oraita level; rejects Shach/Levush and Pri Chadash. §87:26: derabanan for meitah/zachar/dam (consistent with Rema). Consistent with mechaber/rema encoding; preserved for explicit ashk_ah provenance.

---

## Ready for Phase 2
All corpus-prep requirements satisfied. ✅
