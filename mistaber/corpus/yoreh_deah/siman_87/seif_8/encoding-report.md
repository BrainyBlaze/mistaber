# Encoding Report — YD 87:8
## Нсиювей де-халва: кодирование

**Дата:** 2026-06-02  
**Сессия:** c2bac3a7-1736-492f-9ece-3a0e14842635

---

## Изменённые файлы

| Файл | Тип | Изменение |
|------|-----|-----------|
| `dsl/schema/sorts.hll` | Изменён | +`nasiyovei_d_chalva` в `@enum(food_category, ...)` |
| `dsl/corpus/yd_87/base.hll` | Изменён | +guard `not food_type(F, nasiyovei_d_chalva)` в `mixture_has_chalav` + `@encoding_note` ED-87-8-002 |
| `dsl/corpus/yd_87/seif_8.hll` | Создан | 18 правил, 4 предиката, 230 строк |

---

## Новые предикаты

| Предикат | Тип | Значение |
|----------|-----|---------|
| `nasiyovei_d_chalva` | food_category | Сыворотка из сырного сгустка (до варки/снятия пены) |
| `mixture_has_nasiyovei/1` | derived | Смесь содержит нсиювей де-халва |
| `is_nasiyovei_chalav_mixture/1` | derived | Бехема + нсиювей (де-Орайта) |
| `is_nasiyovei_of_mixture/1` | derived | Эоф + нсиювей (де-Рабанан) |
| `is_nasiyovei_chaya_mixture/1` | derived | Чая + нсиювей (де-Рабанан) |

---

## Правила по мирам

### Mechaber (де-Орайта — бехема + нсиювей)

| ID правила | Действие | Мадрега | Источники |
|------------|----------|---------|-----------|
| `r_nasiyovei_issur_achiila` | achiila | d_oraita | SA 87:8, BY 87:7, Тур, Хуллин 114а, Тора |
| `r_nasiyovei_issur_bishul` | bishul | d_oraita | SA 87:8, BY 87:7, Тур |
| `r_nasiyovei_issur_hanaah` | hanaah | d_oraita | SA 87:8, BY 87:7, PMG SD 87:23 |

Аннотация на `r_nasiyovei_issur_achiila`:  
`machloket_tosafot_behag_pri_chadash_derabanan_bilvad`  
`pmg_sd_87_23_hanaah_assur_afilu_hefsed_meruba`

### Rema (де-Орайта — нет глоссы, согласие)

| ID правила | Действие | Мадрега |
|------------|----------|---------|
| `r_nasiyovei_issur_achiila_rema` | achiila | d_oraita |
| `r_nasiyovei_issur_bishul_rema` | bishul | d_oraita |
| `r_nasiyovei_issur_hanaah_rema` | hanaah | d_oraita |

### Граничные случаи (де-Рабанан)

| ID правила | Мир | Действие | Смесь |
|------------|-----|----------|-------|
| `r_nasiyovei_of_issur_achiila` | mechaber | achiila | эоф+нсиювей |
| `r_nasiyovei_of_issur_bishul` | mechaber | bishul | эоф+нсиювей |
| `r_nasiyovei_of_heter_hanaah` | mechaber | hanaah→heter | эоф+нсиювей |
| `r_nasiyovei_chaya_issur_achiila` | mechaber | achiila | чая+нсиювей |
| `r_nasiyovei_chaya_issur_bishul` | mechaber | bishul | чая+нсиювей |
| `r_nasiyovei_chaya_heter_hanaah` | mechaber | hanaah→heter | чая+нсиювей |
| *(+6 rema-версий)* | rema | — | — |

---

## Трассируемость решений

| ID | Тип | Выбор | Правила HLL |
|----|-----|-------|-------------|
| ED-87-8-001 | event_identification | Смесь нсиювей+бехема | `is_nasiyovei_chalav_mixture/1`, `mixture_has_nasiyovei/1` |
| ED-87-8-002 | feature_selection | Стадия обработки | `nasiyovei_d_chalva` food_category + guard в `base.hll` |
| ED-87-8-003 | category_assignment | Де-Орайта (mechaber/rema) | `r_nasiyovei_issur_*` (3+3 правила) + PMG annotation |
| ED-87-8-004 | boundary_case | Только бехема = де-Орайта | `is_nasiyovei_of_mixture`, `is_nasiyovei_chaya_mixture` + d'rabanan правила |

---

## Итоги компиляции

- **Всего правил:** 18
- **Миры:** mechaber, rema
- **Новые предикаты:** 4 (`@declare`)
- **Новая категория:** `nasiyovei_d_chalva` (в enum + guard)
- **Билд:** ✅ успешно (`python -m mistaber.dsl.build`)
- **Реестр:** `nasiyovei_d_chalva` зарегистрирован в `meta.lp`
