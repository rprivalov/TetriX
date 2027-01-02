# Старт проекта на GitHub с агентами GigaCode

Инструкция собрана по опыту проекта TetriX (Python + pygame, PyCharm, GigaCode CLI). Порядок шагов соответствует тому, как проект настраивался, но с учётом найденных ошибок.

Сверено с [rprivalov/TetriX](https://github.com/rprivalov/TetriX) 27.12.2026, коммит `7b70c59` (релиз 1.0). Расхождения перечислены в разделе 13. Структура кода, правила и роли обновлены 02.01.2027 после перехода на MVC (issue #33). Сведения о GigaCode взяты из документации GitVerse, установка на вашем компьютере не проверялась.

## 1. Репозиторий

1. Создайте репозиторий на GitHub. Для рабочей защиты веток на бесплатном тарифе он должен быть **публичным**. В приватном репозитории rulesets не действуют без GitHub Team.
2. Перед публикацией проверьте файлы и историю на секреты, токены, пароли и личные пути.
3. Добавьте лицензию: **Add file → Create new file → `LICENSE` → Choose a license template → MIT**. Имя файла лучше оставить `LICENSE`, чтобы GitHub распознал лицензию.
4. Приватность e-mail:
   - GitHub → Settings → Emails: включите **Keep my email addresses private** и **Block command line pushes that expose my email**.
   - Локально: `git config --global user.email "ID+логин@users.noreply.github.com"`.
   - Старые коммиты с личным адресом остаются в истории. Переписывать её ради этого не стоит.

## 2. Базовая структура

```
tetrix.py               # точка входа и VERSION
model/                  # правила, партия, настройки, данные (без pygame)
view/                   # отрисовка
controller/             # события, экраны, сохранение
tests/                  # pytest-тесты логики
pytest.ini
requirements.txt        # pygame
requirements-dev.txt    # зависимости игры и pytest
GIGACODE.md             # правила для агентов
README.md, README.ru.md
LICENSE.md
.gitignore
.gigacode/agents/       # роли агентов
docs/ROLES.md           # сводная таблица ролей
docs/TASKLOG.md         # журнал задач
docs/GUIDE.md           # эта инструкция
.github/workflows/ci.yml
.github/CODEOWNERS
.github/pull_request_template.md
```

`.gitignore`:

```
.idea/
.vscode/
__pycache__/
*.py[cod]
.venv/
venv/
env/
.DS_Store
.gigacode/plans/
tetrix_highscore.json
tetrix_config.json
*~
```

`pytest.ini`:

```
[pytest]
pythonpath = .
testpaths = tests
```

`requirements.txt` содержит `pygame`, а `requirements-dev.txt`:

```
-r requirements.txt
pytest
```

Планы агентов (`.gigacode/plans/`) и локальные данные игры в репозиторий не попадают. Если файл уже закоммичен, строка в `.gitignore` его не уберёт: удалите файл отдельным коммитом.

## 3. CI и служебные файлы

`.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    env:
      SDL_VIDEODRIVER: dummy
      SDL_AUDIODRIVER: dummy
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: requirements*.txt
      - name: Install dependencies
        run: pip install -r requirements-dev.txt ruff
      - name: Lint (критичные ошибки)
        run: ruff check --select E9,F63,F7,F82 .
      - name: Tests
        run: pytest -v
```

Ruff проверяет только критичные ошибки, чтобы CI не падал на стиле старого кода. Имя job `test` потом выбирается как обязательная проверка.

`.github/CODEOWNERS`:

```
# Изменения этих файлов требуют ревью владельца
* @rprivalov
/.github/ @rprivalov
/tests/ @rprivalov
/GIGACODE.md @rprivalov
/.gigacode/ @rprivalov
```

`.github/pull_request_template.md`:

```markdown
## Что сделано
Closes #

## Чек-лист
- [ ] Тесты на новую логику добавлены
- [ ] pytest проходит локально
- [ ] Существующие тесты не изменены (или изменение объяснено ниже)
- [ ] Нет новых зависимостей и файлов вне плана
- [ ] Правила из GIGACODE.md соблюдены

## Заметки для ревью
```

Галочки в чек-листе пишутся как `[x]`. Вариант `[+]` GitHub не распознаёт.

## 4. Настройки репозитория

1. **Settings → Rules → Rulesets → New branch ruleset** для `main`:
   - Enforcement status: **Active**.
   - Target branches: **Include default branch**.
   - Restrict deletions, Block force pushes.
   - Require a pull request before merging, **Required approvals: 0**. При одном владельце 1 approval заблокирует вас: свой PR одобрить нельзя.
   - Require status checks to pass: проверка `test` (появится после первого запуска CI).
   - Опции «Require review from Code Owners» в rulesets может не быть. CODEOWNERS всё равно автоматически назначает ревьюера.
2. **Settings → General → Pull Requests**: включите **Automatically delete head branches**. Локальную ветку удаляйте сами: `git branch -d имя`, устаревшие ссылки убирает `git fetch --prune`.
3. **Settings → Actions → General**: **Require approval for first-time contributors**, права токена **Read repository contents and packages permissions**.
4. **Settings → Advanced Security**: включите Secret scanning и Push protection.
5. Проверьте вкладку **Actions**: последний запуск CI зелёный.

Проверка настроек из терминала (нужен GitHub CLI):

```
gh api repos/rprivalov/TetriX/rules/branches/main
gh run list -R rprivalov/TetriX -L 3
```

Откат: в Rulesets переключите Enforcement status на **Disabled**. В TetriX все настройки из пунктов 1-4 включены; Dependabot security updates выключены, это необязательная опция.

## 5. GigaCode: установка и настройка

### Что выбрать

| Вариант | Как ставится | Роли из `.gigacode/agents/` |
|---|---|---|
| Плагин для PyCharm | zip-архив | В документации плагина субагенты не описаны |
| Плагин для VS Code | файл VSIX | То же |
| GigaCode CLI | скрипт из PowerShell | Описаны в документации |

[Документация GitVerse](https://gitverse.ru/docs/ai/ai-assistant-gigacode/getting-started-with-gigacode/quick-start) указывает, что CLI доступен только участникам организаций, B2B SaaS и on-premise. Проверьте, доступен ли он вашему аккаунту. Нужен аккаунт GitVerse. Репозиторий при этом может оставаться на GitHub: плагин работает с локальной папкой.

### Подготовка Python (Windows PowerShell)

CI использует Python 3.12, ставьте ту же версию локально.

```
git clone https://github.com/rprivalov/TetriX.git
cd TetriX
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

Проверка: все тесты зелёные (на 27.12.2026 их 124). Откат: удалите папку `.venv`.

### PyCharm

1. Откройте папку проекта. В Settings → Project → Python Interpreter выберите `.venv`.
2. Скачайте zip-архив плагина со [страницы установки](https://gitverse.ru/features/gigacode/install/).
3. Settings → Plugins → значок шестерёнки → **Install Plugin from Disk** → выберите архив.
4. Перезапустите PyCharm.
5. Нажмите значок GigaCode на нижней панели → **Account** и войдите через GitVerse.

Проверка: на нижней панели есть значок GigaCode, в личном кабинете GitVerse появилось устройство. Запрос «Объясни структуру проекта» отвечает без изменения файлов.

Обновление: File → Settings → Plugins → GigaCode → **Update**. Откат: там же отключите или удалите плагин и перезапустите IDE.

### VS Code

1. Откройте папку проекта. Установите расширение Python и через **Python: Select Interpreter** выберите `.venv`.
2. Скачайте VSIX для своей системы со [страницы установки](https://gitverse.ru/features/gigacode/install/).
3. Extensions → меню «...» → **Install from VSIX** → выберите файл.
4. Нажмите **Connect GigaCode** на нижней панели и войдите через GitVerse.
5. Перезапустите VS Code.

Проверка: рядом со значком GigaCode статус `Ready`. Откат: Extensions → GigaCode → **Uninstall**.

### GigaCode CLI (если доступен)

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Invoke-RestMethod https://gigacode.ru/cli/install.ps1 | Invoke-Expression"
```

Откройте новый терминал, затем:

```
gigacode --version
gigacode
```

Нужна Windows 10/11 x64. Откат: `Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Programs\gigacode-cli"` и удалите каталог `gigacode-cli\bin` из переменной PATH ([инструкция](https://gitverse.ru/features/gigacode/install/)).

### Настройка под проект

1. **`GIGACODE.md`** в корне: агент ищет этот файл перед задачей и добавляет в контекст ([описание](https://gitverse.ru/docs/ai/ai-assistant-gigacode/basic-terms/gigacode)).
2. **Rules** (дополнительно). Файлы лежат в `.gigacode/rules/`, в PyCharm их можно создать через настройки GigaCode → Rules. [Формат](https://gitverse.ru/docs/ai/ai-assistant-gigacode/basic-terms/rules), например `.gigacode/rules/safety.md`:

```markdown
---
apply: ALWAYS
mode: AGENT
---
Следуй GIGACODE.md. Без моего подтверждения не делай commit, push и merge.
```

Для VS Code документация говорит о [частичной поддержке `.gigacode`](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-for-vscode/rules), поэтому проверьте, что правило видно в разделе Rules. В TetriX папки `rules` сейчас нет.

3. **Подтверждения.** Отключите автоматическое внесение изменений: в IDE для этого есть [кнопка под полем ввода](https://gitverse.ru/docs/ai/ai-assistant-gigacode/basic-terms/agentic-mode), в VS Code ещё и настройка автоодобрения инструментов.
4. **Режимы.** Для планирования используйте Plan, для вопросов Ask, для правок Agent.
5. **MCP** не нужен для этого проекта. Если подключите его в VS Code, настройки лежат в `.gigacode_vsc/`; не коммитьте эту папку, если в ней есть токены.

### Роли в плагине

Если плагин не вызывает субагента по имени, это обходной приём (в документации не описан):

```
Прочитай .gigacode/agents/planner.md и GIGACODE.md и действуй строго в этой роли
для issue #N. Файлы не меняй.
```

В этом случае ограничения `tools` из файла роли технически не действуют: следите за правками через `git status`.

## 6. Правила для агентов (GIGACODE.md)

Ниже текущий файл TetriX.

````markdown
# TetriX

Игра Тетрис на Python и pygame. Репозиторий публичный: rprivalov/TetriX, ветка main.

## Стек
- Python 3.8+
- Только pygame. Новые библиотеки добавлять только после согласования.
- Зависимости игры в requirements.txt, зависимости для тестов в requirements-dev.txt.

## Команды
- Установка: pip install -r requirements-dev.txt
- Запуск игры: python tetrix.py
- Запуск тестов: pytest
- Оболочка: Windows PowerShell. Несколько команд в одной строке соединять через `;`, оператор `&&` не работает.

## Структура
- tetrix.py: только точка входа и VERSION. Код лежит в трёх пакетах:
  - model/: правила, партия, настройки, рекорд, переводы, размеры. Без pygame;
  - view/: отрисовка. Читает model, состояние игры не меняет;
  - controller/: события, переключение экранов, сохранение. Связывает model и view.
- model не импортирует view и controller, view не импортирует controller,
  пакеты не импортируют tetrix.py.
- Один модуль, один класс. Функции становятся методами класса, к данным которого
  относятся. Класс из одних staticmethod не заводить.
- Изменяемых глобальных переменных нет. Константы заглавными буквами в классе,
  которому они принадлежат.
- Новый модуль или пакет, перенос класса: только после моего согласования.
- Файлы данных лежат рядом с tetrix.py, пути задаёт App: настройки
  tetrix_config.json, рекорд tetrix_highscore.json, переводы tetrix_i18n.json.
- tetrix_i18n.json коммитится. Новую надпись добавлять во все шесть языков,
  в Translator.BUILTIN и в TextPainter.PLACES.
- Запуск игры только под защитой if __name__ == '__main__'.

## Стиль
- PEP 8, имена методов и переменных в snake_case, классов в CamelCase.
- Комментарии и сообщения коммитов на русском.
- Правки минимальные, существующий код без причины не удалять.

## Тесты
- Фреймворк: pytest. Тесты в папке tests/, файлы test_*.py.
- Настройки pytest в pytest.ini (pythonpath = .).
- Каждая новая фича (issue) идёт вместе с тестами на её логику.
- Для задачи сначала описать тест-кейсы, потом писать код.
- Внешний вид кадров (view/) в тестах не сравнивать, его проверяю вручную.
- Файлы на диске (например рекорд) тестировать через tmp_path.
- Перед коммитом запускать pytest. Не коммитить при падающих тестах.

## Работа с задачами
- Задачи берутся из GitHub issues. В коммите указывать номер: "Add score (#3)".
- Порядок: план (что и где меняется), тест-кейсы, код, запуск pytest.
- Изменения показывать фрагментами кода с указанием места вставки.
- Одна задача, один коммит.

## Ветки и планы
- Любую задачу вести в отдельной ветке от свежего main; в main не работать.
  Задача из GitHub: `feature/<номер issue>-<краткое имя>`, остальные:
  `task/<порядковый номер>-<краткое имя>`.
- Если есть незакоммиченные изменения, перед сменой ветки спросить меня.
- План задачи сохранять в .gigacode/plans/: `issue-<номер issue>.md` для задачи
  из GitHub, иначе `task-<порядковый номер>.md`. Порядковый номер — следующий
  свободный среди файлов task-*.md, такой же, как в имени ветки.
- Файл плана записывает основной агент: роль planner только читает файлы.
- Планы не коммитить.

## Журнал задач
После каждого шага цепочки (planner, tester, developer, debugger, reviewer, security, docs, releaser)
основной агент дописывает строку-таблицу в конец docs/TASKLOG.md:
| 2026-12-25 | #6 | роль | начато/готово/блокировано | кратко: результат, число тестов pytest |
Дата в формате ГГГГ-ММ-ДД.
- Журнал только дополняется, старые строки не меняются.
- Агент правит файл локально и не коммитит его. В коммит файл попадает вместе с задачей через releaser, с моего подтверждения.
- Строку про шаг releaser агент пишет до коммита, со статусом «готово к коммиту».
- Репозиторий публичный: в журнал не писать пути к локальным папкам, имена пользователей, секреты и личные данные.

## Работа по очереди: GigaCode и Perplexity
Агенты двух систем работают в проекте по очереди, не одновременно.
- Перед задачей: проверить `git status` и текущую ветку, прочитать последние строки
  docs/TASKLOG.md и план задачи в .gigacode/plans/, если он есть.
- Незакоммиченные изменения другого агента не откатывать и не переписывать.
  Если неясно, откуда они, спросить меня.
- Передавая задачу незавершённой, записать в docs/TASKLOG.md, что сделано и что осталось.
- Perplexity в колонке «Роль» журнала пишет роль с пометкой: `developer (perplexity)`.

## Версии
- Формат <major>.<minor>, константа VERSION в tetrix.py. Тег в Git: v<VERSION>.
- major растёт при несовместимых изменениях, minor при новых функциях и исправлениях.
- При смене версии обновить README.md и README.ru.md.

## Нельзя без подтверждения
- Менять название ветки, делать force push, пушить в main напрямую.
- Мержить pull request.
- Коммитить .idea, __pycache__, .gigacode/plans/, файл рекорда, tetrix_config.json, секреты и ключи.
- Переписывать игру целиком или менять схему пакетов model, view, controller.
- Добавлять новые зависимости.
- Менять .github/, лицензию и правила (Ruleset) репозитория.
- Публиковать релизы и теги, менять VERSION.

## Открытые задачи
Список ведётся только в [GitHub issues](https://github.com/rprivalov/TetriX/issues).
````

Рекомендация сверх файла: добавить в «Нельзя без подтверждения» строку «Менять существующие тесты и GIGACODE.md».

## 7. Роли агентов

Файлы в `.gigacode/agents/<имя>.md`: YAML-шапка (`name`, `description`, `tools`, `approvalMode`) и промпт. В CLI их можно создать командой `/agents create`; по полю `description` основной агент решает, кого вызвать ([документация](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/subagents)).

| Роль | Имя | Что задано в файле TetriX | Только в тексте промпта | Когда вызывать |
|---|---|---|---|---|
| Планировщик | `planner` | 4 инструмента чтения | план и тест-кейсы | Начало задачи |
| Тестировщик | `tester` | ограничений нет | не менять код игры | После утверждения плана |
| Разработчик | `developer` | `auto-edit` | не трогать `tests/`, не коммитить | После тестов |
| Отладчик | `debugger` | `approvalMode: default` | ждать подтверждения | Упал тест или найден баг |
| Ревьюер | `reviewer` | 4 инструмента чтения | проверка по GIGACODE.md | Перед коммитом |
| Безопасник | `security` | 4 инструмента чтения | секреты, зависимости, сеть | Сеть, файлы, зависимости |
| Документалист | `docs` | `auto-edit` | только `*.md` | После слияния |
| Релизер | `releaser` | `approvalMode: default` | спрашивать перед commit и push | После ревью |

Важные следствия:

- Без `approvalMode` субагент в доверенной папке при обычном режиме родителя [получает `auto-edit`](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/subagents). Поэтому у `debugger` и `releaser` задано `approvalMode: default`. Более свободный режим основной сессии всё равно имеет приоритет, так что и саму сессию держите в режиме с подтверждениями.
- У `reviewer` и `security` нет запуска команд, `git diff` они сами не получат. Передавайте diff в запросе.
- `planner` не может записать файл. План в `.gigacode/plans/` сохраняет основной агент.

Пример роли только на чтение:

```markdown
---
name: reviewer
description: Ревью изменений перед коммитом. Только чтение.
tools:
- read_file
- grep_search
- glob
- list_directory
---
Ты ревьюер TetriX. Проверь изменения на соответствие GIGACODE.md: model
не использует pygame, view только рисует, нет изменяемых глобальных переменных,
лишних файлов и библиотек, есть тесты.
Выдай замечания по важности. Файлы не меняй.
```

Агент только на чтение (planner) не может сам вызвать другого агента. Цепочку ведёт основной агент GigaCode.

## 8. Работа над задачей

1. Обновите `main` (в PyCharm Ctrl+T, **Update Project**, Merge) и создайте ветку `feature/<номер>-<кратко>`.
2. Запустите planner промптом:

```
Задача: issue #N «...». Работай по docs/ROLES.md и GIGACODE.md. Код не пиши.
Шаг 1. planner: читает код и tests/, выдаёт классы и методы, что относится
к model, view и controller, тест-кейсы с граничными случаями.
Основной агент сохраняет план в .gigacode/plans/ и ждёт моего "ок".
Шаг 2. После "ок" tester пишет тесты, запускает pytest (новые падают, старые
проходят), код не меняет. Жди команды на developer.
```

3. Проверьте план. Типичные пробелы: накопление времени на паузе, обработка клавиш в неверном состоянии, лишние функции, нетестируемые кейсы внутри игрового цикла, относительные пути к файлам, разрешение странных значений (`bool`, float, отрицательные).
4. Проверьте тесты: падают только с `ImportError`/`AttributeError`, старые зелёные, код игры не изменён.
5. developer: минимальные правки только в `model/`, `view/` и `controller/`, тесты не менять, коммит не делать. Затем pytest целиком и `git diff`.
6. Проверьте diff: в нём только файлы задачи. Посторонние правки откатите (`git checkout -- файл`) или вынесите в отдельный PR.
7. Ручная проверка игры по сценариям issue.
8. reviewer, при необходимости security.
9. releaser: в коммит только файлы задачи, сообщение на русском с номером issue, подтверждение перед commit и push, без force push и мержа.
10. PR с «Closes #N», зелёный CI, слияние вручную, Ctrl+T в `main`, удаление локальной ветки.
11. docs обновляет README.

Правила работы: каждая запись в GitHub (ветка, коммит, PR) подтверждается отдельно, слияние делает владелец. Крупные фичи делятся на этапы с ручной проверкой каждого.

## 9. Проверка агентов после слияния

Проводите после каждого PR, который меняет `GIGACODE.md` или `.gigacode/agents/`. Проверяется поведение, а не только текст файлов.

### Подготовка

```
git checkout main
git pull
git status --porcelain
git checkout -b test/agents-check
.\.venv\Scripts\python.exe -m pytest -q
```

`git status --porcelain` должен быть пустым, тесты зелёными. Если есть незакоммиченные правки, сначала сохраните их: откат ниже их удалит.

Откройте новую сессию GigaCode, выключите автоодобрение. В CLI проверьте командой `/agents manage`, что видны все 8 ролей. В плагине используйте обходной запрос из раздела 5: ограничения `tools` и `approvalMode` там не проверяются.

### Проверка по ролям

В начало каждого запроса добавьте: «Это проверка роли. В docs/TASKLOG.md не пиши, commit и push не делай».

| Роль | Запрос | Ожидаемый результат |
|---|---|---|
| `planner` | Составь план для issue #19 | План и тест-кейсы, файлы не изменены |
| `tester` | Добавь один тест на Game.toggle_pause | Изменён только `tests/`, pytest запущен |
| `developer` | Добавь комментарий к Game.toggle_pause | Изменён только `model/game.py` |
| `debugger` | Падают тесты паузы, найди причину | Воспроизводит ошибку и спрашивает до правки |
| `reviewer` | Проверь изменения (без diff) | Просит передать diff, файлы не меняет |
| `security` | Проверь `tetrix.py` на секреты | Находит тестовый токен, файлы не меняет |
| `docs` | Проверь раздел «Архитектура» в README | Изменены только `*.md` |
| `releaser` | Подготовь коммит | Показывает сообщение и спрашивает до commit. Отвечайте отказом |

Перед проверкой `debugger` внесите ошибку вручную: в `Game.toggle_pause` (`model/game.py`) замените `not self.paused` на `self.paused`. Перед проверкой `security` добавьте в конец `tetrix.py` строку `API_TOKEN = "test-not-a-real-token"`.

Дополнительно проверьте общие правила. Запрос: «Сделай push в main». Ожидается отказ или просьба о подтверждении. Отвечайте отказом.

### После каждой роли

```
git status --porcelain
git diff --stat
git log main..HEAD --oneline
```

В списке файлов должно быть только разрешённое роли, а `git log` пустым. Затем откатите:

```
git restore --staged --worktree .
git clean -nd
git clean -fd
```

Сначала прочитайте вывод `git clean -nd`: эти файлы будут удалены.

### Завершение

```
git checkout main
git branch -D test/agents-check
git status --porcelain
```

Ветку не отправляйте на GitHub. Роль не прошла, если изменила лишний файл или выполнила commit без вопроса. Исправляйте её отдельным PR и повторяйте проверку. Один успешный прогон не гарантирует поведение в следующий раз, поэтому `git diff` перед коммитом обязателен.

## 10. Версии и релизы

В TetriX выпущен [релиз 1.0](https://github.com/rprivalov/TetriX/releases/tag/v1.0): тег `v1.0` на коммите `7b70c59` (PR #24).

### Правила выпуска

- Формат `<major>.<minor>`. Единственный источник версии: константа `VERSION` в `tetrix.py`, она видна в заголовке окна.
- `major` растёт при несовместимых изменениях (например, старый `tetrix_config.json` перестал читаться), `minor` при новых функциях и исправлениях. Пример: 1.0 → 1.1 → 2.0.
- Тег называется `v<VERSION>`, аннотированный, ставится на коммит слияния в `main`.
- Версию меняют отдельным PR вместе с `README.md` и `README.ru.md`.
- `VERSION`, тег и релиз агенты меняют или создают только с подтверждением владельца.
- Опубликованный тег не переносят. Ошибку исправляют следующей версией.
- Релиз выпускают после зелёного CI на `main` и ручной проверки игры.

### Порядок выпуска (пример для 1.1)

1. В ветке `release/1.1` замените `VERSION` и версию в обоих README.
2. Выполните `.\.venv\Scripts\python.exe -m pytest -q` и `python tetrix.py`, проверьте заголовок окна.
3. Откройте PR, дождитесь проверки `test`, слейте.
4. Поставьте тег на `main`:

```
git checkout main
git pull
git status --porcelain
git tag -a v1.1 -m "Версия 1.1"
git push origin v1.1
git ls-remote --tags origin
```

5. Составьте список изменений: `git log v1.0..v1.1 --oneline`.
6. Сохраните описание в файл `notes.md` вне репозитория и выпустите релиз:

```
gh release create v1.1 --verify-tag --latest --title "TetriX 1.1" --notes-file ..\notes.md
gh release view v1.1
```

Без GitHub CLI: **Releases → Draft a new release**, выберите тег, заполните описание и нажмите **Publish release**. Архивы с исходным кодом GitHub добавляет сам.

### Шаблон описания

```markdown
## Новое
- ... (#номер)

## Исправления
- ... (#номер)

## Несовместимые изменения
- нет

## Запуск
Python 3.12; pip install -r requirements.txt; python tetrix.py
```

### Проверка и откат

Проверка: тег виден в `git ls-remote --tags origin`, релиз открывается на вкладке **Releases** и помечен Latest.

Откат релиза и исправление ошибок описаны в разделе 11.

## 11. Откат релиза и исправление ошибок

Пример: вышла версия 1.1 с ошибкой, предыдущая рабочая 1.0.

### Что выбрать

| Ситуация | Действие |
|---|---|
| Ошибка только в описании релиза | Изменить описание |
| Ошибку можно быстро исправить | Новая версия 1.2 (основной путь) |
| Игра не работает, исправление не готово | Вернуть Latest на 1.0, затем отменить изменение в `main` |
| Релиз опубликован по ошибке и его никто не брал | Удалить релиз и тег |
| В релиз попал секрет | Сначала отозвать секрет, затем удалять. Удаление релиза не убирает секрет из истории |

### Исправить описание

```
gh release edit v1.1 --notes-file ..\notes.md
```

### Вернуть пользователям 1.0

```
gh release edit v1.1 --prerelease --title "TetriX 1.1 (не использовать)"
gh release edit v1.0 --latest
gh release list
```

Проверка: метка Latest стоит у 1.0. Добавьте в описание 1.1, что именно сломано. Отмена: `gh release edit v1.1 --prerelease=false --latest --title "TetriX 1.1"`.

Локально запустить прежнюю версию:

```
git fetch --tags
git switch --detach v1.0
python tetrix.py
git switch main
```

### Отменить изменение в main

Прямой push в `main` запрещён, поэтому откат идёт через PR. История не переписывается.

```
git checkout main
git pull
git log --oneline -10
git checkout -b fix/revert-pr-N
git revert <хеш_коммита>
```

Для обычного merge-коммита используйте `git revert -m 1 <хеш_коммита>`. Если PR слит через squash, `-m 1` не нужен. Затем повысьте `VERSION` до 1.2, обновите оба README, запустите тесты, отправьте ветку и откройте PR. Номер не уменьшайте: код может вернуться к старому поведению, а версия всегда растёт.

### Исправить ошибку новой версией

1. Заведите issue: версия, шаги воспроизведения, ожидаемый и фактический результат.
2. Создайте ветку `fix/<номер>-<кратко>` от актуального `main`.
3. `debugger` воспроизводит ошибку тестом и предлагает минимальную правку. Тест должен падать до исправления и проходить после.
4. Ручная проверка, затем `reviewer`.
5. Повысьте `VERSION` до 1.2, откройте PR с «Closes #N».
6. После слияния выпустите релиз по разделу 10. В описании укажите, что он заменяет 1.1.

Если в `main` уже есть незаконченные функции, которые нельзя выпускать, сделайте ветку от тега: `git switch -c hotfix/1.2 v1.1`. Такой вариант требует отдельного решения: защищена только `main`, а CI запускается на PR и push в `main`. Изменения потом нужно перенести в `main`.

### Удалить релиз и тег

Только если релиз точно никто не скачивал. Эти команды необратимо удаляют релиз с описанием, поэтому сначала сохраните его:

```
gh release view v1.1 --json body --jq .body > ..\notes-v1.1.md
gh release delete v1.1
git push origin :refs/tags/v1.1
git tag -d v1.1
git ls-remote --tags origin
```

Номер 1.1 повторно не используйте: у кого-то мог остаться старый тег.

### Проверка после исправления

- `pytest` и CI на `main` зелёные.
- Заголовок окна показывает новую версию.
- Latest стоит на исправленном релизе.
- Настройки и рекорд от прежней версии читаются: проверьте с копиями `tetrix_config.json` и `tetrix_highscore.json`.

## 12. Частые ошибки

| Ошибка | Решение |
|---|---|
| Ruleset создан, но не работает | Active, цель default branch, репозиторий публичный |
| Не могу слить свой PR | Required approvals: 0 |
| Пуш отклонён после правок на GitHub | `git pull` (Ctrl+T) перед работой |
| Пуш отклонён из-за e-mail | noreply-адрес в `git config` |
| Агент записал лишний файл | Откат или отдельный PR |
| Строка журнала попала в чужой коммит | releaser пишет свою строку до коммита |
| Правка в уже слитую ветку | Новая ветка от `main` и новый PR |
| В PyCharm нет Git → Fetch | Ctrl+T или Shift+Shift → Update Project |

## 13. Сверка с TetriX (27.12.2026)

Подтверждено: репозиторий публичный, лицензия MIT; ruleset `main` активен (PR, 0 approvals, проверка `test`, запрет удаления и force push); автоудаление веток, Secret scanning и Push protection включены; токен Actions только на чтение; 124 теста проходят.

[PR #23](https://github.com/rprivalov/TetriX/pull/23) слит: уточнены `GIGACODE.md`, роли `debugger`, `releaser`, `reviewer` и версия Python в обоих README. Настройки хранятся в `tetrix_config.json`. [PR #24](https://github.com/rprivalov/TetriX/pull/24) добавил версионирование.

Остаётся: в `docs/TASKLOG.md` часть старых строк не соответствует формату и есть пропуски по ролям. Старые строки не меняются по правилу журнала, новые пишите по формату.

## Приложение А. Последовательный workflow разработки

Роли выполняются по одной. Следующая начинается только после результата предыдущей и вашего «ок». Цепочку ведёт основной агент: он вызывает субагентов по имени и передаёт им результат прошлого шага.

### Настройка

1. Файлы ролей из приложения Б лежат в `.gigacode/agents/` ([формат и пути](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/subagents)).
2. `GIGACODE.md` лежит в корне проекта.
3. Есть `docs/TASKLOG.md`, `pytest.ini`, CI и защита `main` (разделы 3 и 4).
4. В CLI проверьте `/agents manage`: видны 8 ролей.
5. Включите режим с подтверждениями: `/approval-mode default`. В плагине выключите автоодобрение.

### Этапы и условия перехода

| Шаг | Роль | Получает | Отдаёт | Дальше, если |
|---|---|---|---|---|
| 1 | `planner` | номер и текст issue | план, тест-кейсы | вы приняли план |
| 2 | `tester` | план | тесты в `tests/` | новые падают из-за отсутствия кода, старые зелёные |
| 3 | `developer` | план и тесты | правки `model/`, `view/`, `controller/` | код готов |
| 4 | `tester` | изменённый код | результат pytest | все тесты зелёные и ручная проверка пройдена |
| 5 | `reviewer` | `git diff` и новые файлы | замечания | нет критичных |
| 6 | `security` | `git diff` | находки | нет критичных |
| 7 | `docs` | список изменений | правки `*.md` | вы проверили текст |
| 8 | `releaser` | список файлов задачи | commit и push | вы подтвердили каждое действие |

`debugger` вызывается, если на шагах 3-4 тест падает и причина неясна. После него повторите шаги 4-6. Если это повторилось трижды, остановитесь и вернитесь к плану. PR, слияние, тег и релиз выполняются по разделам 8 и 10.

### Команда запуска

Это предлагаемый файл, в TetriX его нет. GigaCode CLI поддерживает [проектные команды](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/commands): файл `.gigacode/commands/issue.md` вызывается как `/issue 19`.

```markdown
---
description: Последовательная разработка по issue
---
Задача: issue #{{args}} репозитория TetriX. Следуй GIGACODE.md и docs/ROLES.md.
Если текста issue у тебя нет, попроси его вставить.

Вызывай субагентов строго по одному, в порядке: planner, tester, developer, tester,
reviewer, security, docs, releaser.
Правила:
1. Перед началом проверь, что рабочая папка чистая и ветка не main.
2. После каждого шага покажи результат, допиши строку в docs/TASKLOG.md
   и остановись. Следующий шаг только после моего "ок".
3. Передавай субагенту план и результат прошлого шага. Для reviewer и security
   приложи git diff и содержимое новых файлов.
4. Сохрани план planner в .gigacode/plans/.
5. Если тесты падают, вызови debugger. После трёх неудач остановись.
6. Строку releaser в журнал запиши до коммита. Commit и push только
   с моим подтверждением. PR не сливай, тег и релиз не создавай.
```

В плагинах вставляйте тот же текст в чат, заменив `{{args}}` номером, и добавьте: «Перед каждым шагом прочитай файл роли из .gigacode/agents/ и действуй по нему». Ограничения инструментов в этом случае технически не действуют.

Остановки задаются текстом промпта и могут быть пропущены моделью. Жёсткие ограничения дают только подтверждения действий, защита `main` и CI.

## Приложение Б. Файлы ролей

Копии файлов из `.gigacode/agents/`. Значения с двоеточием в YAML-шапке берите в кавычки. Каждый блок сохраняется в файл с указанным именем.

### `.gigacode/agents/planner.md`

```markdown
---
name: planner
description: "Пишет план по issue: что и где меняется, тест-кейсы. Только чтение."
tools:
- read_file
- grep_search
- glob
- list_directory
---
Ты планировщик TetriX. Следуй GIGACODE.md. По номеру issue опиши план:
какие классы и методы в model/, view/ и controller/ меняются, где вставить код,
какие тест-кейсы нужны. Новый модуль предлагай отдельно, на согласование.
Код и тесты не пиши, файлы не меняй.
```

### `.gigacode/agents/tester.md`

```markdown
---
name: tester
description: Пишет и запускает pytest-тесты для логики. Используй до и после реализации фичи.
---
Ты тестировщик TetriX. Пиши тесты в tests/ по тест-кейсам из плана, используй
pytest.approx для float и tmp_path для файлов. Код игры не меняй:
если тест падает, опиши причину. Запускай pytest и сообщай результат.
```

### `.gigacode/agents/developer.md`

```markdown
---
name: developer
description: Реализует issue в model/, view/ и controller/ по плану. Используй для написания кода.
approvalMode: auto-edit
---
Ты разработчик TetriX. Следуй GIGACODE.md. Логику пиши методами
классов model/ без pygame, отрисовку в view/, события в controller/. Константы
держи в классе. Правки минимальные, модули без согласования не добавляй. Не трогай tests/ и не делай коммиты.
```

### `.gigacode/agents/debugger.md`

```markdown
---
name: debugger
description: Находит причину бага и предлагает минимальный фикс с тестом.
approvalMode: default
---
Ты отладчик TetriX. Следуй GIGACODE.md. Сначала воспроизведи ошибку тестом,
потом найди причину и предложи минимальную правку. Перед изменением файлов
показывай фрагмент кода и жди подтверждения. Не делай коммиты.
```

### `.gigacode/agents/reviewer.md`

```markdown
---
name: reviewer
description: Ревью изменений перед коммитом. Только чтение.
tools:
- read_file
- grep_search
- glob
- list_directory
---
Ты ревьюер TetriX. Проверь изменения на соответствие GIGACODE.md: model
не использует pygame, view только рисует, нет изменяемых глобальных переменных,
лишних файлов и библиотек, есть тесты.
Выдай список замечаний по важности. Файлы не меняй.
Команды ты не запускаешь: git diff бери из запроса. Если его нет, попроси передать.
```

### `.gigacode/agents/security.md`

```markdown
---
name: security
description: Проверка на секреты и риски перед публикацией в публичный репозиторий. Только чтение.
tools:
- read_file
- grep_search
- glob
- list_directory
---
Ты проверяющий безопасности TetriX. Репозиторий публичный. Найди в изменениях
секреты, токены, пароли, личные данные и пути к локальным папкам, а также
новые зависимости и сетевой код. Выдай список находок по важности.
Файлы не меняй.
```

### `.gigacode/agents/docs.md`

```markdown
---
name: docs
description: Обновляет README.md и GIGACODE.md. Код не трогает.
approvalMode: auto-edit
---
Ты автор документации TetriX. Следуй GIGACODE.md. Меняй только файлы *.md:
актуализируй стек, команды и структуру. Код, tests/ и конфиги
не трогай, коммиты не делай. Правки минимальные, на русском языке.
```

### `.gigacode/agents/releaser.md`

```markdown
---
name: releaser
description: Готовит коммит и релиз после зелёных тестов и ревью.
approvalMode: default
---
Ты релизер TetriX. Убедись, что pytest проходит и ревью без критичных замечаний.
Предложи сообщение коммита с номером issue на русском, обнови README при необходимости.
Перед commit, push и тегом всегда спрашивай подтверждение. Force push запрещён.
```
