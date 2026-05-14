# Review Package — YD 87:3 (Basar Bechalav — Species Classification)

**Session:** 30b54ffd-84ba-4d53-aec4-19fb578b48f1  
**Siman/Seif:** Yoreh Deah 87, Seif 3  
**Branch:** session/RNekhoda/yd_87-3_validation  
**Generated:** 2026-05-14

---

## Summary

Seif 87:3 classifies the basar bechalav prohibition by species type: beheima (d'oraita), chaya/of (d'rabanan), dag/chagav (fully mutar per Mechaber). The encoding encodes 5 decisions (3 definitive, 2 probable), 3 machloket positions (Bach, minhag_ashk_fish_dairy, Rema maras-ayin), and applies 2 encoding fixes discovered during validate phase.

### Encoding Fixes Applied During Validate

1. **Q004** — `rema.hll`: Added `not mixture_has_basar(M,beheima)` guard to `r_rema_bb_tamei_tahor_heter_bishul`. Without this, Rema world emitted both `issur(bishul,d_rabanan)` (from seif 4 kal-vachomer) and `heter(bishul)` (from general tamei+tahor rule). Fix restores correct seif 4 override.

2. **Q014** — Two-part fix:
   - `yd_87/base.hll`: Added `kashrut_status(F,tahor)` guard to `mixture_has_chalav`. Without this, tamei milk (e.g., pig milk) triggered `is_chaya_chalav_mixture` → issur via BB chaya rule (wrong ground).
   - `mechaber.hll`: Added `r_bb_tamei_tahor_issur_achiila_mechaber` — `asserts(mechaber, issur(achiila, M, d_oraita)) :- is_tamei_tahor_cross_mixture(M)`. Grounds achiila issur correctly in tamei per se (Vayikra 11:4, Rambam MA 2:1).

---

## Encoded Rules

### World: mechaber (YD 87:3 canonical pesak)

| Rule ID | Makor | Madrega | Head |
|---|---|---|---|
| r_bb_beheima_achiila | SA YD 87:1 | d_oraita | issur(achiila,M,d_oraita) |
| r_bb_beheima_bishul | SA YD 87:1 | d_oraita | issur(bishul,M,d_oraita) |
| r_bb_beheima_hanaah | SA YD 87:1 | d_oraita | issur(hanaah,M,d_oraita) |
| r_bb_of_achiila | SA YD 87:3 | d_rabanan | issur(achiila,M,d_rabanan) |
| r_bb_of_bishul_mutar | SA YD 87:3 | — | heter(bishul,M) |
| r_bb_of_hanaah_mutar | SA YD 87:3 | — | heter(hanaah,M) |
| r_bb_chaya_achiila | SA YD 87:3 | d_rabanan | issur(achiila,M,d_rabanan) |
| r_bb_chaya_bishul_mutar | SA YD 87:3 | — | heter(bishul,M) |
| r_bb_chaya_hanaah_mutar | SA YD 87:3 | — | heter(hanaah,M) |
| r_bb_dag_full_heter_mechaber_achiila | SA 87:3, Taz 87:3, Shach 87:3:1 | — | heter(achiila,M) |
| r_bb_dag_full_heter_mechaber_bishul | SA 87:3, Taz 87:3 | — | heter(bishul,M) |
| r_bb_dag_full_heter_mechaber_hanaah | SA 87:3 | — | heter(hanaah,M) |
| r_bb_chagav_full_heter_mechaber_* | SA 87:3, Rambam MA 9:5 | — | heter(*,M) |
| r_bb_tamei_tahor_issur_achiila_mechaber | SA 87:3, Rambam MA 2:1, Vayikra 11:4 | d_oraita | issur(achiila,M,d_oraita) |
| r_bb_tamei_tahor_heter_bishul_mechaber | SA 87:3, Rambam MA 9:3, Shach 87:3:1 | — | heter(bishul,M) |
| r_bb_tamei_tahor_heter_hanaah_mechaber | SA 87:3, Rambam MA 9:3, Shach 87:3:1 | — | heter(hanaah,M) |

### Machloket Positions

| World | Claim | Source |
|---|---|---|
| bach | issur(achiila,M,d_rabanan) for tamei+tahor | Bach YD 87 |
| minhag_ashk_fish_dairy | chumra(achiila/bishul,M,minhag_maris) for dag+chalav | Kaf HaChayim |
| rema | requires_maras_ayin_marker(M,beheima) for beheima+almond_milk | Rema YD 87:3 |

---

## QA Results (15/15 pass)

All 15 user-approved questions passed on final iteration. 2 encoding issues found and fixed during validate:
- Q004 (rema dual-state) — fixed
- Q014 (wrong BB ground for tamei milk) — fixed

---

## Encoding Decisions

See full YAML at: `mistaber/corpus/yoreh_deah/siman_87/seif_3/encoding-decisions.yaml`

| ID | Type | Confidence | Summary |
|---|---|---|---|
| ED-87-3-001 | event_identification | definitive | Mixture-centric predicates (is_X_chalav_mixture) |
| ED-87-3-002 | feature_selection | definitive | species × kashrut_status × action_type |
| ED-87-3-003 | category_assignment | probable | World-stratified pesak: mechaber canonical, Bach/minhag as separate worlds |
| ED-87-3-004 | boundary_case | probable | Sort boundaries: beheima={shor,seh,ez}, chaya/of/dag/chagav per Rambam |
| ED-87-3-005 | category_assignment | definitive | maras_ayin as warning atom, not integrity constraint |
