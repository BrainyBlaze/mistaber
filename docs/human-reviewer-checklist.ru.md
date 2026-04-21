# Чеклист для человека-рецензента — Mistaber Encoding Agent

**Для кого:** галахический эксперт (рав / талмид-хахам), который ведёт сессию кодирования.
**Зачем:** вовремя поймать, когда агент пропустил или обошёл обязательный шаг — тогда вы его останавливаете и требуете исправить.

Читать код агента **не нужно**. Всё перечисленное видно из:
- **дашборда** (состояние сессии, чекпоинты, заметки, цепочка источников),
- каталога сессии **`.mistaber-artifacts/`** внутри её worktree,
- **транскрипта агента** в терминале (tool calls, xclingo-трассы).

Каждая сессия кодирования выполняется в изолированном worktree по пути
`/app/.worktrees/sessions/<user_id>/<session_name>/` на своей ветке
`session/<user_id>/<session_name>`. Запись агента в файлы загнана в эту
песочницу хуком `path-validator.py`.

Если какой-то ☐ остаётся пустым, а агент уже хочет двигаться дальше — прерывайте и требуйте закрыть пункт.

---

## 1. Принуждается хуками (агент **физически не может** обойти — но знать о них полезно)

Если у агента tool-call падает с сообщением, начинающимся на «BLOCKED:» — сработал один из этих хуков:

- ☐ **`ontology-guard`** — Write/Edit в `mistaber/ontology/**` запрещён. Агент обязан писать в `dsl/` и запускать `python -m mistaber.dsl.build`.
- ☐ **`clingo-guard`** — `import clingo` / `subprocess clingo …` запрещён. Только `mistaber` CLI или `MistaberEngine`.
- ☐ **`sefaria-guard`** — `WebFetch` / прямые HTTP-запросы на sefaria.org запрещены. Только `mcp__sefaria_*` инструменты.
- ☐ **`phase-gate`** — Write в файл сеифа без одобренного соответствующего чекпоинта запрещён.
- ☐ **`validator-gate`** — вызов `mcp__mistaber__session_update_checkpoint(..., status="pending_review")` отклоняется, если `.mistaber-artifacts/validation-report-{phase}.md` не содержит `passed: true`.
- ☐ **`git-commit-guard`** — `git commit` с файлами онтологии без одобренного `review` запрещён; `git push origin main/master` запрещён (push допустим только в session-ветки).
- ☐ **`command-sandbox`** — блокирует `git push --force` (требуется `--force-with-lease`), `git reset --hard`, `git clean -f`, `git checkout .`, `git restore .`, широкий `rm -rf`, `chmod 777`, `curl | sh`.

Если агент ухитряется обойти что-то из вышеперечисленного — это уже баг платформы (хук не зарегистрирован), не баг агента. Остановитесь и сообщите.

---

## 2. Мягкие нарушения (хуки не ловят — следим вручную)

- ☐ Агент пишет вопрос в YAML-файл вместо того, чтобы спросить через `AskUserQuestion` интерактивно
- ☐ Агент переводит чекпоинт, не сделав по ходу нужных `mcp__mistaber__session_add_note` вызовов
- ☐ Агент запускает `pytest` / `mistaber analyze`, но не показывает вывод в транскрипте
- ☐ Агент коммитит без того, чтобы все три pytest-набора были зелёные (backend + plugin + engine)
- ☐ Агент говорит «готово», а сессия в дашборде так и не дошла до `phase == commit` + `status == complete`

---

## 3. Фаза 1 — corpus-prep

### Артефакты (внутри `.mistaber-artifacts/`)

- ☐ `corpus-report-YD-{siman}-{seif}.md`
- ☐ `corpus-sources-YD-{siman}-{seif}.yaml` — со ссылками на Sefaria
- ☐ `corpus-chain-YD-{siman}-{seif}.mermaid`
- ☐ `encoding-decisions-YD-{siman}-{seif}.yaml` — **хотя бы по одному решению каждого из четырёх типов**: `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`
- ☐ `validation-report-corpus-prep.md` с `passed: true`

### Дашборд

- ☐ Чекпоинт проходит `not_started` → `in_progress` → `pending_review` → `approved`
- ☐ `mcp__mistaber__session_log_source_fetch` — по одной записи на каждую Sefaria-ссылку из отчёта
- ☐ `mcp__mistaber__session_add_note` — ≥5 заметок, в том числе по одной на каждое принятое решение
- ☐ `state.complexity_score` заполнен; `state.dependencies.required` непустой
- ☐ В `metadata` чекпоинта есть `decisionsCount`

### Галахическое содержимое

- ☐ Основной текст — именно нужный `Shulchan Aruch Yoreh De'ah` (симан и сеиф)
- ☐ Комментарии соответствуют симану (Шах, Таз, Бейт Йосеф, Даркей Моше, Гра, Арух ха-Шулхан, Ялкут Йосеф — по релевантности)
- ☐ Rationale каждого решения ссылается на конкретную сугию Талмуда или поскима, а не на общие слова
- ☐ У каждого решения в `alternatives` есть хотя бы одна другая разумная трактовка с понятным `not_chosen_because`
- ☐ Уровень `confidence: definitive / probable / debatable` соответствует реальному раввинскому консенсусу

---

## 4. Фаза 2 — hll-encode

### Артефакты

- ☐ Новый `.hll` файл в `mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll` (никогда не в `ontology/`)
- ☐ `python -m mistaber.dsl.build` прошёл успешно — ищите `Build complete.` в транскрипте; файл `mistaber/ontology/corpus/yd_{siman}/seif_{seif}.lp` существует и свежее исходника `.hll`
- ☐ `encoding-report-YD-{siman}-{seif}.md`
- ☐ `validation-report-hll-encode.md` с `passed: true`

### Инварианты содержимого (проверяются валидатором)

- ☐ Директива `@world(…)` в начале файла
- ☐ У каждого блока правил — `@rule(id)` + `@makor([...])` + `@madrega(level)`
- ☐ У каждого нового предиката — `@declare(name, [arg_sorts], hebrew="…", english="…")`
- ☐ У каждого нового сорта — `@sort`; у нового перечисления — `@enum`
- ☐ В каждом `@encoding_note` есть cross-reference на идентификатор решения (`ED-{siman}-{seif}-{NNN}`) из Фазы 1
- ☐ Каждая сторона махлокета закодирована — например, и `asserts(mechaber, …)`, и `asserts(rema, …)` / пара `override`, где применимо
- ☐ Идентификаторы правил не конфликтуют с уже существующими в корпусе

### Дашборд

- ☐ ≥5 заметок; в `metadata` чекпоинта — `rulesCount` и `worlds` (список)

---

## 5. Фаза 3 — validate

### Артефакты

- ☐ `.mistaber-artifacts/tests/scenario_pos_{siman}_{seif}.hll` — позитивный сценарий, в котором правила ДОЛЖНЫ сработать
- ☐ `.mistaber-artifacts/tests/scenario_neg_{siman}_{seif}.hll` — негативный, в котором НЕ должны
- ☐ `.mistaber-artifacts/tests/test_yd_{siman}_{seif}.py` — pytest через `MistaberEngine.analyze()`
- ☐ `validation-report-validate.md` с `passed: true`

### Директивы `@show` в каждом сценарии (без них трасса — шум)

Откройте каждый `.hll`-сценарий и убедитесь, что проекция включает:

- ☐ `@show(holds/2)` — предикат финального ответа
- ☐ `@show(asserts/2)` — отличает утверждение-здесь от только-унаследованного
- ☐ `@show(holds_via/3)` — показывает, КАК утверждение попало в каждый мир (`asserted` / `endorsed` / `inherited(parent)`)
- ☐ `@show(<new_helper_predicate>/N)` — на каждый новый helper-предикат из кодирования (например, `@show(is_beheima_chalav_mixture/1)`)
- ☐ Для махлокет-сценариев: `@show(overridden/2)` и `@show(override/3)` — чтобы ребро override было явным
- ☐ Для спорных постановлений: `@show` на конкретную форму, использованную в кодировании (`sakana/1`, `heter/2`, нужная арность `issur`)

И не проекция: **НЕТ** `@show(food/1)` / `@show(mixture/1)` / `@show(contains/2)` — это входы сценария, они только засоряют трассу.

### Запуски в транскрипте агента

- ☐ `mistaber --ontology ./mistaber/ontology analyze <scenario.hll> --world <w>` — по одному запуску на каждый релевантный мир (минимум mechaber + rema; плюс любой родитель/потомок, на которого влияет кодирование)
- ☐ `mistaber --ontology ./mistaber/ontology machloket "<pattern>"` — на каждый спорный топик
- ☐ `mistaber --ontology ./mistaber/ontology explain "<target_atom>" --world <w> --facts "<scenario>"` — по одному на каждое ключевое `holds(...)`, вводимое кодированием
- ☐ `pytest .mistaber-artifacts/tests/` — все новые тесты зелёные

### Контракт xclingo-дерева (для каждого `explain`-запуска)

- ☐ Глубина дерева ≥3 (вывод → `holds_via(…)` → `asserts(W, …)` или `endorses(W, …)` → тело правила → факты сценария)
- ☐ Сработавшее правило идентифицируется по `@rule(id)` — совпадает с Фазой 2
- ☐ `@makor`-источники в узле правила прослеживаются до SA симан:сеиф, Талмуда, Торы или комментатора
- ☐ Для унаследованных утверждений: в дереве есть `holds_via(inherited(<parent>), …)` и ветка `accessible(<child>, <parent>)`
- ☐ Для эндорс-утверждений: `holds_via(endorsed, …)` виден отдельно от `asserted`
- ☐ Для override: `explain` на переопределённом атоме в переопределяющем мире возвращает **пустую деривацию** (правильно); вместо этого `explain` на `overridden(Prop, W)` — увидите, как сработало само правило override

### Галахическое содержимое по выводам сценариев

- ☐ Атомы `d_oraita` видны только там, где запрет д'орайта (из Торы)
- ☐ Атомы `d_rabanan` — только где это д'раббанан
- ☐ `sakana`-атомы — только где источник говорит о опасности (а не об иссуре как таковом)
- ☐ В махлокет-сценариях — непересекающиеся множества `holds(...)` в двух мирах
- ☐ Наследование по Крипке срабатывает только там, где дочерний мир явно не сделал override
- ☐ `holding_strength(strong, …)` — только у прямо утверждённых позиций; `moderate` — у унаследованных от непосредственного родителя. Если в мире с чистым наследованием кодирование объявляет «strong» — это баг.

### Дашборд

- ☐ ≥4 заметок; в `metadata` — `test_results` и `compile_results`

---

## 6. Фаза 4 — review (интерактивное подтверждение: галаха + техника)

Каждый пункт ниже агент ОБЯЗАН задать через `AskUserQuestion`, а не вываливать списком оптом. Если всё равно вываливает — требуйте спросить заново, поштучно.

### Галахическая точность

- ☐ Точность постановления — кодирование совпадает с реальным пескином Шулхана Аруха
- ☐ Условия — все условия из источника захвачены
- ☐ Исключения — все исключения корректно закодированы
- ☐ Мадрега — уровни d_oraita / d_rabanan / минhаг соответствуют источнику
- ☐ Махлокет — все стороны представлены корректно, а не сведены в одну
- ☐ Цепочка источников (makor) — ссылки точны и полны (сверка по Sefaria)
- ☐ Контекст — различие lechatchila / bedi'avad, если оно релевантно
- ☐ Практическая галаха — закодированные правила совпадают с общепринятым пескином

### Техническая точность

- ☐ Предикаты из реестра (без самоделочных имён)
- ☐ Переменные корректно scoped (без unsafe vars)
- ☐ NAF используется только для легитимных исключений
- ☐ Наследование между мирами задействовано правильно
- ☐ Механизм override применён для несогласий
- ☐ Новые словарные директивы присутствуют (`@declare` / `@sort` / `@enum`)
- ☐ `@encoding_note` на каждом неочевидном правиле
- ☐ Build даёт ноль warning-ов

### Подтверждение решений (по каждому отдельно)

На КАЖДОЕ решение из `encoding-decisions.yaml`:

- ☐ Решение показано вместе с альтернативами + `confidence` + `practical_impact`
- ☐ Правила HLL, которые его реализуют, перечислены (по `@rule(id)`)
- ☐ Ваш вердикт зафиксирован в YAML как `reviewed: true` с отметкой времени
- ☐ У каждого «debatable» решения есть явная заметка на будущее

### Артефакты + дашборд

- ☐ `review-package-YD-{siman}-{seif}.md` присутствует
- ☐ У каждого решения в `encoding-decisions.yaml` стоит `reviewed: true`
- ☐ ≥5 заметок; в `metadata` — `checklistProgress == "complete"`
- ☐ `validation-report-review.md` с `passed: true`

---

## 7. Фаза 5 — commit (архивирование + git + Copilot-луп)

### Предкоммитные проверки (хуки сверяют; должны быть все зелёные)

- ☐ Все четыре предыдущих чекпоинта — `approved` в дашборде
- ☐ `ruff check .` — exit 0
- ☐ `ruff format --check .` — exit 0
- ☐ `mypy --config-file pyproject.toml` — exit 0
- ☐ `cd dashboard/backend && PYTHONPATH=. pytest tests/ -q` — exit 0 (backend suite)
- ☐ `cd marketplace/plugins/mistaber-skills && pytest tests/ -q` — exit 0 (plugin suite)
- ☐ `pytest tests/ -q` — exit 0 (engine / repo-root suite)

### Раскладка архива — инвариант «сессия действительно завершена»

> Сессия считается завершённой **только** если все три пункта ниже попали в
> один и тот же коммит. Если хотя бы одного нет — кодирование считается
> незавершённым, независимо от прохождения тестов, мёржа PR или статуса в
> дашборде. Явно проверяйте каждый пункт перед одобрением commit-фазы.

- ☐ **Исходник в dsl/corpus сохранён** — `mistaber/dsl/corpus/yd_{N}/seif_{M}.hll` (или siman-ный эквивалент) поставлен в `git add` и закоммичен. Это источник правды, по которому можно перегенерировать всё остальное; копии в `.mistaber-artifacts/` одной недостаточно.
- ☐ **Архив корпуса сохранён** — `mistaber/corpus/yoreh_deah/siman_{N}/seif_{M}/` содержит полный набор артефактов (corpus-report, sources, chain, encoding-decisions, encoding-report, validation-report, review-package, tests/).
- ☐ **corpus-manifest.yaml обновлён** — в `mistaber/corpus/corpus-manifest.yaml` есть строка для `{N}:{M}` со статусом, commit-hash'ем, путём к архиву, именем ревьюера, датой завершения и количеством правил/миров; эта строка попала в тот же коммит, что и DSL-исходник и архив выше.

Сгенерированные артефакты тоже должны присутствовать: `ontology/corpus/yd_{N}/seif_{M}.lp` (результат `python -m mistaber.dsl.build`), плюс любые обновления `base.yaml` / `meta.lp`, которые выдал билд.

### Сообщение коммита

- ☐ Следует конвенции `feat(ontology): encode YD {siman}:{seif} - {topic}`
- ☐ Указывает: число правил, миры, число тестов
- ☐ Указывает: решения по уровням confidence (`{definitive}/{probable}/{debatable}`)
- ☐ Содержит строку `Reviewed-by: {ваше имя}`
- ☐ Содержит атрибуцию `Co-authored-by: Mistaber Code <code@mistaber.ai>`

### Post-commit Copilot-луп

- ☐ После создания PR агент запускает `/mistaber-review-copilot {PR_NUMBER}`
- ☐ До 10 итераций с обработкой комментариев `copilot[bot]` и `github-advanced-security[bot]`
- ☐ По каждому комментарию — триаж через `AskUserQuestion`: Fix / Reply / Skip (решаете вы)
- ☐ Каждое выбранное Fix перед push прогоняется через валидатор на уровне commit

### Финальная валидация + дашборд

- ☐ `validation-report-commit.md` с `passed: true`
- ☐ В `metadata` — `commit_hash` и `files_committed`
- ☐ ≥4 заметок по фазе

---

## 8. Итоговая проверка (перед закрытием сессии)

- ☐ Сессия в дашборде — `phase == commit` + `status == complete`
- ☐ Все пять файлов `validation-report-*.md` есть, у всех `passed: true`
- ☐ PR смёржен в main; ветка `session/{user}/{seif}` удалена и локально, **и** на origin
- ☐ Архив корпуса виден в дашборде в разделе Corpus Coverage
- ☐ Открыв свежезакодированный сеиф в Ontology Browser, вы видите добавленные миры и правила
- ☐ **Повторная проверка трёхчастного инварианта завершения** (§7 «Раскладка архива»): `dsl/corpus/yd_{N}/seif_{M}.hll` на месте, `corpus/yoreh_deah/siman_{N}/seif_{M}/` наполнен, строка в `corpus/corpus-manifest.yaml` для этого сеифа — всё попало в один и тот же коммит. Без трёх вместе сессия **не** считается завершённой, что бы ещё ни прошло.
