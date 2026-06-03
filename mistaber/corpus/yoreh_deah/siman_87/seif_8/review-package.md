# Review Package — YD 87:8
## Нсиювей де-халва и мей-халав: граница де-Орайта

**Дата:** 2026-06-03  
**Сессия:** c2bac3a7-1736-492f-9ece-3a0e14842635  
**Ветвь:** session/RNekhoda/yd_87-8

---

## 1. Краткое резюме

| Метрика | Значение |
|---------|---------|
| Правил закодировано | 18 |
| Миры | mechaber, rema |
| Махлокет | 1 (Рош/ША де-Орайта vs Тосафот/Бахаг/При Хадаш де-Рабанан) |
| Сложность | 4/10 |
| Корпус-prep | ✅ Утверждён (RNekhoda) |
| hll-encode | ✅ Утверждён (RNekhoda) |
| Validate | ✅ Пройден (11/11 pytest, 15/15 QA) |
| Билд | ✅ Чистый (39 файлов) |

### Ключевые решения

1. **ED-87-8-001**: Событие = смесь нсиювей + бехема (не производство сыра)
2. **ED-87-8-002**: Признак = стадия обработки (до/после варки/снятия пены)
3. **ED-87-8-003**: Де-Орайта для бехема+нсиювей; de-rabanan позиция через annotation()
4. **ED-87-8-004**: Граница — только бехема = де-Орайта; эоф/чая = де-Рабанан

### Исправления в процессе review

- **HA-5**: Удалены `torah("shemot:23:19")` и `torah("shemot:34:26")` из makor для `r_nasiyovei_issur_achiila` и `r_nasiyovei_issur_bishul`. Шмот 23:19 — источник общего запрета BB, не специфического постановления Роша о нсиювей. Билд чистый после исправления.

---

## 2. Верификация источников

### Первоисточник (иврит)

```
יש מי שאומר דנסיובי דחלבא (פי' חלב המתמצת מקפאון הגבינה) אינם בכלל מי חלב
ואסור מן התורה אלא מי חלב היינו אחר שעושים הגבינה מבשלים הנסיובי והאוכל צף
מלמעלה ולא נשאר בו אלא מים בעלמא זהו הנקרא מי חלב
```

### Цепочка дериваций

```
Тора (Шмот 23:19)
    ↓
Тосефта Хуллин 8:3 — פטור для мей-халав
    ↓
Хуллин 114а — Реш Лакиш: мей-халав ≠ халав для BB
    ├→ Тосафот + Бахаг + При Хадаш: нсиювей = де-Рабанан
    └→ Рош on Chullin 8:51:2 — «ואני אומר דנסיובי דחלבא אסור מדאורייתא»
                ↓
           Тур ЙД 87 (передаёт Роша: «כתב א"א הרא"ש ז"ל»)
                ↓
           Бет Йосеф 87:7 (цитирует Тур, передаёт слова Роша «ואני אומר»)
                ↓
           ША ЙД 87:8 («йеш ми ше-омер» = Рош)
                ↓
           Пери Мегадим SD 87:23: ханаа запрещена даже при хефсед-мерубе
```

### Комментарии

| Комментатор | Локация | Позиция |
|-------------|---------|---------|
| Рош | Chullin 8:51:2 | «ואני אומר» — первоисточник |
| Шах | sk 23 | Перекрёстная ссылка → ЙД 81:5 |
| Пелети | sk 16 | Тосафот/Бахаг: де-Рабанан (махлокет) |
| Баэр Хетев | sk 20 | Отсылает к Шаху на ЙД 81:5 |
| Каф Га-Хаим | sk 71 | ША принимает Роша; де-Орайта даже hefsed meruba |
| Пери Мегадим | SD 87:23 | Следуем Мехаберу; ханаа запрещена |

---

## 3. Обзор кодирования

### Новый food_category

`nasiyovei_d_chalva` — добавлен в `@enum(food_category, ...)` в `sorts.hll`. Guarded out из `mixture_has_chalav` в `base.hll` (guard + `@encoding_note` ED-87-8-002).

### Ключевые правила

**Mechaber/Rema — де-Орайта (бехема + нсиювей):**
```prolog
@rule(r_nasiyovei_issur_achiila)
@makor([sa("yd:87:8"), beit_yosef("yd:87:7"), tur("yd:87"),
        rosh("chullin:8:51:2"), bab("chullin:114a")])
@madrega(d_oraita)
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_nasiyovei_chalav_mixture(M), is_derech_bishul(M),
    not is_tamei_tahor_cross_mixture(M).
annotation(mechaber, r_nasiyovei_issur_achiila,
    machloket_tosafot_behag_pri_chadash_derabanan_bilvad).
```

**PMG — ханаа при хефсед-мерубе:**
```prolog
@rule(r_nasiyovei_issur_hanaah)
@makor([sa("yd:87:8"), beit_yosef("yd:87:7"), pmg("sd:87:23"),
        tur("yd:87"), rosh("chullin:8:51:2"), bab("chullin:114a")])
@madrega(d_oraita)
asserts(mechaber, issur(hanaah, M, d_oraita)) :- ...
annotation(mechaber, r_nasiyovei_issur_hanaah,
    pmg_sd_87_23_hanaah_assur_afilu_hefsed_meruba).
```

**Граница — эоф/чая + нсиювей = де-Рабанан:**
```prolog
@rule(r_nasiyovei_of_issur_achiila)
@makor([sa("yd:87:8"), sa("yd:87:3"), peleti("yd:87:16")])
@madrega(d_rabanan)
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_nasiyovei_of_mixture(M).

@rule(r_nasiyovei_of_heter_hanaah)
asserts(mechaber, heter(hanaah, M)) :- is_nasiyovei_of_mixture(M).
```

### Трассируемость Statement → Rule

| Statement | Rule ID | Мир | Мадрега |
|-----------|---------|-----|---------|
| s1: нсиювей ≠ мей-халав | nasiyovei_d_chalva category | base | — |
| s2: асур мин-Га-Тора | r_nasiyovei_issur_achiila/bishul/hanaah | mechaber/rema | d_oraita |
| s3: мей-халав определение | mei_chalav_thin (seif_6) | — | d_rabanan |
| (граница) эоф+нсиювей | r_nasiyovei_of_* | mechaber/rema | d_rabanan |
| (граница) чая+нсиювей | r_nasiyovei_chaya_* | mechaber/rema | d_rabanan |

---

## 4. Доказательства валидации

### Результаты тестов

| Категория | Прошло | Провалилось |
|-----------|--------|-------------|
| pytest test_yd_87_8.py | 11 | 0 |
| Tech-health | 19 | 0 |
| QA семантический экзамен | 15/15 | 0 |
| Махлокет annotation | ✅ | — |

### Ключевые выводы движка

```
# Q001: бехема + нсиювей = де-Орайта
is_nasiyovei_chalav_mixture(m1) = True
asserts(mechaber, issur(hanaah, m1, d_oraita)) = True

# Q002: мей-халав = де-Рабанан, НЕ де-Орайта
is_nasiyovei_chalav_mixture(m2) = False
asserts(mechaber, issur(achiila, m2, d_rabanan)) = True

# Q005: эоф + нсиювей = де-Рабанан
asserts(mechaber, heter(hanaah, m5)) = True  (не де-Орайта)
```

### Исправление найденное при валидации

`is_derech_bishul` default rule добавлена в seif_8.hll для `is_nasiyovei_chalav_mixture` (по аналогии с seif_1 для бехемы). Без неё hanaah/achiila de'oraita не выводились для сценариев без `cooking_method_of(M, derech_bishul)`.

---

## 5. Вопросы и замечания

### Замечания рецензента (в ходе review)

1. **HA-5 (устранено)**: Torah из makor убрана — Шмот 23:19 не прямой источник Роша о нсиювей, общий BB из Торы наследуется через mechaber.hll.

### Открытые вопросы

- Q015 марит айн для нсиювей+эоф: существующий модуль (seif_4/shach.hll) не охватывает нсиювей-специфические случаи (только тамей/тахор). При необходимости — будущее расширение.

### Готовность к commit

- ✅ `dsl/corpus/yd_87/seif_8.hll` существует
- ✅ Архивный путь: `mistaber/corpus/yoreh_deah/siman_87/seif_8/`
- ⚠️ `mistaber/corpus/corpus-manifest.yaml` — обязательное обновление в фазе commit (без него сессия не считается завершённой)

---

## 6. Encoding Decisions Review

| ID | Тип | Выбор | Уверенность | Статус |
|----|-----|-------|-------------|--------|
| ED-87-8-001 | event_identification | Смесь нсиювей+бехема | definitive | ✅ Утверждено |
| ED-87-8-002 | feature_selection | Стадия обработки | definitive | ✅ Утверждено |
| ED-87-8-003 | category_assignment | Де-Орайта (mechaber/rema) | probable | ✅ Утверждено |
| ED-87-8-004 | boundary_case | Только бехема = де-Орайта | definitive | ✅ Утверждено |

Все 4 типа утверждены. 0 спорных.

---

## Чеклисты

### Халахическая точность: 5/5 ✅
- HA-1: Псак де-Орайта (с уточнением о трёхчастной структуре из 87:1) ✅
- HA-2: Махлокет атрибуция ✅
- HA-3: Граница эоф/чая ✅
- HA-4: Ханаа при хефсед-мерубе ✅
- HA-5: Цепочка макора (исправлена) ✅

### Техническая точность: 4/4 ✅
- TA-1: Предикаты и @declare ✅
- TA-2: Rule IDs ✅
- TA-3: @encoding_note с ED-cross-refs ✅
- TA-4: Билд чистый ✅

### Решения о кодировании: 4/4 ✅
- ED-87-8-001 ✅ ED-87-8-002 ✅ ED-87-8-003 ✅ ED-87-8-004 ✅
