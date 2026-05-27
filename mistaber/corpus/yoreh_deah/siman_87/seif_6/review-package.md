# Review Package: YD 87:6

**Reference:** Shulchan Aruch Yoreh De'ah 87:6  
**Session:** fd52cea5-2629-48d5-9527-21f2cb93d8db  
**Date:** 2026-05-27  
**Reviewer:** RNekhoda  
**Status:** pending_review

---

## Overview

Seif 6 encodes six exceptional mixtures that are patur from the d'oraita prohibition of basar bechalav and/or involve non-standard dairy components. Four normative levels are modeled across mechaber, rema, and ashk_ah worlds.

### Four Normative Levels

| Level | Type | Status | Worlds |
|-------|------|--------|--------|
| 4a | Smoked / thermal-water + standard chalav | safek d_oraita l'chumra — d_oraita encoding with patur_malkot annotation | mechaber, rema, ashk_ah |
| 4b | Dam + chalav | d_oraita (mishum dam) — heter bishul + hanaah | all worlds |
| 3 | Chalav meitah + mei_chalav + meat | derabanan issur achiila+bishul; heter hanaah | mechaber, rema, ashk_ah |
| 2 | Chalav zachar behema + meat | derabanan issur achiila+bishul; heter hanaah | mechaber, ashk_ah (explicit); rema=silent |
| 1 | Chalav zachar adam + meat | full heter — lo niqra chalav | rema, ashk_ah |

---

## Checklist

### C1: Primary Text Fidelity

- [ ] SA 87:6 text: «חלב זכר, חלב מתה, מי חלב, עישון, חמי טבריה, דם» — all six cases encoded
- [ ] SA formulation «פטור מן מלקות» (patur from lashes) for smoked/thermal — encoded via annotation(*, *, safek_doraita_patur_malkot)
- [ ] SA «ואסורין מדרבנן» — derabanan issur present for meitah/zachar_b/mei_chalav
- [ ] Rema's yesh omrim — four practical chumrot with bedieved leniency «ובדיעבד אין לחוש»
- [ ] Rema «כחלב ממש» for chalav meitah — derabanan issur (not full d_oraita)

### C2: Talmudic Sources

- [ ] Chulin 113b derivations: three exclusions from «בחלב אמו» — zachar/shchuta/tamei
- [ ] Chulin 114a: mei_chalav excluded from Torah prohibition (Reish Lakish / Tosafot)
- [ ] Shabbat 40b + Pesachim 41a: chamei_tiberya confirmed non-bishul
- [ ] Yerushalmi Nedarim 6: safek for itan (smoking) left open — l'chumra in mechaber world
- [ ] Mishna Makhshirin 6:5: human male milk «לא נקרא חלב» — basis for zachar_adam heter
- [ ] «דם לאו גדי הוא» (Chulin 113b): blood excluded from basar bechalav framework

### C3: Commentary Sources

- [ ] Shach §13: patur b'malkot but issur remains; general framework confirmed
- [ ] Shach §14: «אין חילוק בין מתה לשחוטה» — meitah = shchuta for this issur
- [ ] Shach §15: machloket on dam — Shach says derabanan (encoded as annotation, not world-level override)
- [ ] Shach §16: zachar split into behema (derabanan) vs adam (heter); core interpretive source
- [ ] Shach §17: mei_chalav scope clarification — also derabanan
- [ ] Shach §18–20: yesh omrim precision — stoke/head/winter/hot-rinse conditions
- [ ] Beur HaGra 87:13: smoking = vadai bishul via Yerushalmi Shabbat 7 + Pri Chadash — jurisprudential inference layer encoded as annotation(gra, ...)
- [ ] Maggid Mishneh on Rambam 9:6: derabanan inferred for zachar_behema (not explicit in SA) — makor chain now includes this
- [ ] ArHaSh §87:25–26: explicit derabanan for zachar_behema in ashk_ah; closes inheritance gap

### C4: Encoding Decisions

#### ED-87-6-001 — Event Identification [DEFINITIVE]
**Choice:** Two independent patur axes — (A) non-standard dairy category; (B) non-qualifying bishul method  
**Review:** Is the two-axis separation architecturally clean? Does the is_non_qualifying_bishul_method vs is_safek_bishul_method distinction correctly handle itan (safek) vs chamei_tiberya (confirmed)?

- [ ] Approved
- [ ] Concerns: ___

#### ED-87-6-002 — Feature Selection [DEFINITIVE]
**Choice:** Seven individual mixture predicates; Shach §16 split of chalav_zachar into behema/adam  
**Review:** Is the 7-predicate enumeration complete? Are food_category values sufficient to prevent spurious d'oraita activation from mechaber.hll?

- [ ] Approved
- [ ] Concerns: ___

#### ED-87-6-003 — Category Assignment [DEFINITIVE]
**Choice:** Four-level normative assignment. Level 4 = safek d_oraita l'chumra (not pure derabanan) per Maggid Mishneh on Rambam 9:6. Dam = d_oraita mishum dam, not mishum basar bechalav.  
**Review:** Is safek d_oraita l'chumra encoded as d_oraita with annotation(patur_malkot) the right representation? Should a dedicated `safek_doraita` enum value exist instead?

- [ ] Approved
- [ ] Concerns: ___

#### ED-87-6-004 — Boundary Case [PROBABLE]
**Choice:** Four yesh omrim with Shach precision conditions; mix_wash_waters conditional on hot_rinse_condition; bedieved_ein_lachush for all four  
**Review:** Are the four practical chumrot correctly scoped? Is the hot_rinse_condition gate for mix_wash_waters correct per Shach §19?

- [ ] Approved
- [ ] Concerns: ___

#### ED-87-6-005 — Category Assignment [PROBABLE]
**Choice:** ArHaSh §87:25–26 encodes ashk_ah zachar_behema as d_oraita (safek d_oraita l'chumra, same as Level 4 in ashk_ah). Note: this ALSO added explicit derabanan rules for ashk_ah zachar_behema sourced to §87:26 to close the inheritance gap.  
**Review:** Does ArHaSh §87:26 really intend derabanan (like mechaber) rather than his Level 4 safek d_oraita framework? Are the two ashk_ah rules consistent with each other?

- [ ] Approved
- [ ] Concerns: ___

### C5: World Coverage

- [ ] **mechaber:** smoked/thermal=safek_doraita; meitah/zachar_b/mei_chalav=derabanan; dam=d_oraita mishum dam; zachar_adam=no asserts (mechaber silent)
- [ ] **rema:** adds yesh_omrim (4 chumrot) + bedieved_ein_lachush; zachar_adam heter; chalav meitah «כחלב ממש»; smoked/thermal shared with mechaber
- [ ] **ashk_ah:** explicit zachar_behema derabanan (ArHaSh §87:26); inherits smoked/thermal from rema; all three Level 3 types present
- [ ] **gra:** annotation(gra, r_smoked_issur_achiila, vadai_doraita_with_lashes_...) as jurisprudential inference — NOT a world-level asserts() override

### C6: Open Architectural Questions (non-blocking notes)

1. **chamei_tiberya safek vs confirmed**: annotation `safek_doraita_patur_malkot_yeru_nedarim_6` applies Yerushalmi Nedarim 6 (itan's safek) to chamei_tiberya too. chamei_tiberya is confirmed non-bishul, not safek — some poskim distinguish. Documented in scenario_q002. Requires future analysis.

2. **safek_doraita architectural representation**: Level 4 is encoded as `d_oraita` with annotation(patur_malkot). A future schema improvement would introduce `safek_doraita` as a distinct madrega enum value. Currently `d_oraita + patur_malkot annotation` is a functional equivalent but conflates vadai and safek d_oraita without a dedicated query path.

3. **nesiuvei_dechalba separation**: mei_chalav_thin (seif 6) and nesiuvei_dechalba (seif 8) are distinct food_categories; the boundary holds via separate enum values. Noted for seif 8 encoding.

---

## Artifacts

- `mistaber/dsl/corpus/yd_87/seif_6.hll` — source encoding (rebuilt 2026-05-27)
- `mistaber/corpus/yoreh_deah/siman_87/seif_6/encoding-decisions.yaml` — 5 decisions
- `.mistaber-artifacts/qa-set-YD-87-6.yaml` — 21 approved questions
- `.mistaber-artifacts/validation-report-validate.md` — validator: 18/18 passed
- `.mistaber-artifacts/tests/` — 23 scenario files, test_yd_87_6.py, test_tech_health_yd_87_6.py
