# Validation Report: YD 87:8 — Nasiyovei D'Chalva

**Reference:** YD 87:8  
**Validated:** 2026-06-03  
**Status:** PASSED

---

## Compilation
- HLL Compilation: **passed** (39 files, 0 errors)
- ASP Grounding: **passed**
- Satisfiability: **SAT** (6,648 atoms)

## Bug Found & Fixed During Validation

`is_derech_bishul` в seif_1.hll имеет default только для `is_beheima_chalav_mixture`. Для `is_nasiyovei_chalav_mixture` default отсутствовал, поэтому запреты на аchila/hanaah не выводились без явного `cooking_method_of(M, derech_bishul)` в сценарии. Добавлен аналогичный default в seif_8.hll. Rebuild прошёл чисто.

## Semantic Validation
- Disjointness: **passed** — nasiyovei_d_chalva не пересекается с mei_chalav_thin
- Madrega Consistency: **passed** — все d_oraita правила имеют Torah в makor цепочке
- World Inheritance: **passed** — mechaber/rema оба выводят d_oraita
- Makor Integrity: **passed** — 18 rule blocks, все имеют @makor

## Decision Completeness
- Decision Types: **4/4** (event_identification, feature_selection, category_assignment, boundary_case)
- Total Decisions: 4 (3 definitive, 1 probable)
- Cross-references: 6 @encoding_note, все валидны
- Debatable Decisions: нет

## QA Semantic Exam
- Total Questions: 15
- Pass: **15/15**
- Follow-up Required: 0

| ID | Тема | Результат |
|----|------|-----------|
| Q001 | бехема+нсиювей = де-Орайта | ✅ |
| Q002 | мей-халав = де-Рабанан | ✅ |
| Q003 | махлокет Тосафот/Бахаг | ✅ |
| Q004 | ханаа/хефсед-мерубе | ✅ |
| Q005 | эоф+нсиювей = де-Рабанан | ✅ |
| Q006 | атрибуция «йеш ми ше-омер» | ✅ |
| Q007 | чая+нсиювей | ✅ |
| Q008 | Рема согласен с Мехабером | ✅ |
| Q009 | определение нсиювей/мей-халав | ✅ |
| Q010 | область запрета (3 действия) | ✅ |
| Q011 | При Хадаш | ✅ |
| Q012 | бедиэвед | ✅ |
| Q013 | классификатор стадии обработки | ✅ |
| Q014 | сафек | ✅ |
| Q015 | марит айн (через shach.hll модуль) | ✅ |

## Tech Health
- test_tech_health.py: **19/19 passed**
- test_yd_87_8.py (pytest): **11/11 passed**
- test_path_discipline.py: N/A (existing suite)

## Query Verification
- `is_nasiyovei_chalav_mixture` fires for beheima+nasiyovei ✅
- d_oraita: achiila/bishul/hanaah → mechaber+rema ✅
- d_rabanan: of/chaya+nasiyovei → mechaber+rema ✅
- mei_chalav_thin boundary: NOT d_oraita ✅
- machloket annotation present ✅

## Issues Found
1. **Missing `is_derech_bishul` default for nasiyovei** — FIXED in seif_8.hll
