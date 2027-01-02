# Журнал задач

Формат описан в GIGACODE.md, раздел «Журнал задач».

| Дата | Issue | Роль | Статус | Кратко |
|---|---|---|---|---|
| 2026-12-23 | #6 | planner | готово | план: toggle_paused, advance_fall_time, draw_pause_overlay, 7 тест-кейсов
| 2026-12-23 | #6 | tester | готово | tests/test_pause.py: 7 тестов (все падают — функций ещё нет)
| 2026-12-23 | #6 | developer | готово | реализовано: 2 функции, draw_pause_overlay, main; pytest 27 passed
| 2026-12-23 | #6 | reviewer | готово | одобрено: конвенции GIGACODE.md соблюдены, замечаний нет
| 2026-12-25 | #5 | developer | готово | реализация: read_highscore, save_highscore, draw_score +, save при game over и QUIT, 49 тест passed |
| 2026-12-25 | #5 | releaser | готово к коммиту | коммит: read_highscore, save_highscore, draw_score +, 22 теста, 49 passed |
| 2026-12-26 | #5 | docs | готово | GIGACODE.md обновлён, README.md + README.ru.md, убраны #5 #6 из открытых задач |
| 2026-12-26 | docs | releaser | готово к коммиту | коммит: README.md, README.ru.md, GIGACODE.md, TASKLOG.md, .gitignore |
| 2026-12-26 | #9 | planner | готово | план: 9 настраиваемых параметров, load/save/validate config, экран настроек, 33 тест-кейса |
| 2026-12-26 | #9 | planner | готово | обновлён план: разделён на этап A (файл настроек, 37 тестов) и этап B (экран настроек, 10 тестов), line_scores как list, 4 вопроса владельцу |
| 2026-12-26 | #9 | tester | готово | tests/test_config.py: 36 тестов (все падают — функций ещё нет) |
| 2026-12-26 | #9 | developer | готово | реализация этапа A: DEFAULT_CONFIG, validate_config, load_config, save_config, recalculate_derived, get_default_config; main(config) возвращает bool; 3 функции обновлены, 5 draw_*, 86 тест passed |
| 2026-12-26 | #9 | tester | готово | pytest 86 passed (0 failed): test_config 36, test_level 11, test_score 7, test_highscore 21, test_pause 7, test_clear_rows 1; этап A готов к ручной проверке |
| 2026-12-26 | #9 | planner | готово | обновлён план: решения владельца — show_grid, 4 параметра на экране, английский язык + tr(), max_block_size(screen), clamp_config_to_screen, 24 тест-кейса этапа B |
| 2026-12-26 | #9 | planner | готово | исправления плана: toggle_setting для чекбокса, кнопка Start Game как последний элемент навигации (count=len+1), run_game_session (убрать дублирование), START_BUTTON_RECT, clamp только к рабочей копии, шаг block_size=5, pygame.key.set_repeat, get_screen_size, line_scores без bool, line_clear_score(0)=0, max_block_size тесты исправлены, подсказки без стрелок unicode |
| 2026-12-26 | #9 | planner | готово | финальные правки этапа B: run_game_session(main_window, config) без перезагрузки с диска, set_repeat(0,0) перед игрой, SCREEN_MARGIN=50 константа, max_block_size 1920x1080->49 и 1366x768->33, clamp сохраняет экранное значение, main(main_window, config) везде, KP_Enter+Enter одна ветка, adjust_setting value+step без округления, SimpleNamespace для тестов, удалены тесты 25 и 37, итого ~74 теста |
| 2026-12-26 | #9 | tester | готово | tests/test_settings.py: 37 тестов (toggle_setting, adjust_setting, move_selection, max_block_size, get_screen_size, clamp_config_to_screen, show_grid validation, tr, line_scores, line_clear_score(0)) |
| 2026-12-26 | #9 | developer | готово | реализация этапа B: SETTINGS_FIELDS, toggle_setting, adjust_setting, max_block_size, get_screen_size, clamp_config_to_screen, run_game_session, draw_settings_screen, move_selection, STRINGS, tr, START_BUTTON_RECT, SETTINGS_WIN_W/H, SCREEN_MARGIN, main_menu редизайн, line_clear_score(0)=0, pygame.key.set_repeat, 123 тест passed |
| 2026-12-26 | #9 | tester | готово | pytest 123 passed (0 failed): test_config 37, test_settings 37, test_level 11, test_score 7, test_highscore 21, test_pause 7, test_clear_rows 1; этапы A+B готовы к ручной проверке |
| 2026-12-26 | #9 | reviewer | готово | одобрено: конвенции GIGACODE.md соблюдены, замечаний нет |
| 2026-12-26 | #9 | security | готово | одобрено для публичной публикации: нет секретов, путей, сетевых библиотек, tetrix_config.json в .gitignore |
| 2026-12-26 | #9 | docs | готово | README.ru.md обновлён: экран настроек, 10 параметров, таблица где менять, управление, функции, контроль размера окна |
| 2026-12-26 | #9 | docs | готово | README.md синхронизирован с README.ru.md: идентичная структура, английский перевод всех разделов |
| 2026-12-26 | #9 | releaser | готово | коммит: [#9] Добавить раздел настроек, 10 файлов, +1348/-125, 123 теста, ветка feature/9-settings отправлена, PR готов к созданию |
| 2026-12-27 | #19 | planner (perplexity) | готово | план: draw_panel_text, чистые функции мест 1-11, тесты tests/test_panel.py; код не менялся; ждёт решений владельца по открытым вопросам |
| 2026-12-27 | #19 | planner (perplexity) | готово | уточнён план: общая draw_slot_text, раскладки с разным шагом, 10 тест-кейсов; экран настроек предложен этапом B; создана локальная ветка feature/19-text-output |
| 2026-12-27 | #19 | tester (perplexity) | готово | tests/test_panel.py: 20 тестов этапа A падают до реализации (ожидаемо), остальные 124 passed; дальше developer |
| 2026-12-27 | #19 | developer (perplexity) | готово | этап A: draw_slot_text, resolve_slot, slot_position, SlotCursor, места 1-11, тексты панели через tr() |
| 2026-12-27 | #19 | tester (perplexity) | готово | pytest 144 passed; отрисовка без окна: панель, пауза, игровой цикл; экран настроек совпадает попиксельно; этап A ждёт ручной проверки |
| 2026-12-27 | #19 | tester (perplexity) | готово | после ручной проверки добавлены тесты центровки фигуры и паузы, до реализации 24 падали |
| 2026-12-27 | #19 | developer (perplexity) | готово | следующая фигура по центру под надписью, Paused по центру поля |
| 2026-12-27 | #19 | tester (perplexity) | готово | pytest 168 passed; отрисовка без окна: 7 фигур и пауза; ждёт ручной проверки |
| 2026-12-27 | #19 | reviewer (perplexity) | готово | одобрено, критичных и важных замечаний по коду нет; обновить README.md и README.ru.md на шаге docs |
| 2026-12-27 | #19 | developer (perplexity) | готово | Paused выводится через tr(), pytest 169 passed |
| 2026-12-27 | #19 | security (perplexity) | готово | одобрено: нет секретов, личных данных, локальных путей, сетевого кода и новых зависимостей |
| 2026-12-27 | #19 | docs (perplexity) | готово | README.md и README.ru.md: раздел игровой панели и новые функции |
| 2026-12-27 | #19 | planner (perplexity) | готово | план этапа B: поля экрана настроек через draw_slot_text без изменения вида; ждёт подтверждения |
| 2026-12-27 | #19 | planner (perplexity) | готово | этап B уточнён: поля таблицей, подсказка у выбранной строки вместо статичных; ждёт подтверждения макета |
| 2026-12-27 | #19 | tester (perplexity) | готово | тесты этапа B: позиции таблицы и подсказки, до реализации 9 падали |
| 2026-12-27 | #19 | developer (perplexity) | готово | этап B: настройки таблицей, квадрат с галочкой, подсказка у выбранной строки; README обновлены |
| 2026-12-27 | #19 | tester (perplexity) | готово | pytest 178 passed; отрисовка без окна: 5 положений выбора и выключенная сетка, цикл меню; ждёт ручной проверки |
| 2026-12-27 | #19 | developer (perplexity) | готово | TetriX, Settings, Start Game и таблица по центру окна настроек; ждёт ручной проверки |
| 2026-12-27 | #19 | debugger (perplexity) | готово | вернул надпись Game Over (return True вместо run = False из #9), по центру поля; tests/test_game_over.py; pytest 180 passed |
| 2026-12-27 | #19 | reviewer (perplexity) | готово | этап B и исправление одобрены, критичных и важных замечаний нет |
| 2026-12-27 | #19 | security (perplexity) | готово | этап B и исправление: нет секретов, личных данных, локальных путей, сетевого кода и новых зависимостей |
| 2026-12-27 | #19 | developer (perplexity) | готово | Game Over держится до 30 с или до любой клавиши (первые 500 мс нажатия не считаются), закрытие окна работает |
| 2026-12-27 | #19 | reviewer (perplexity) | готово | ожидание на экране Game Over одобрено, замечаний нет |
| 2026-12-27 | #19 | security (perplexity) | готово | секретов, локальных путей и сетевого кода нет |
| 2026-12-27 | #19 | releaser (perplexity) | готово к коммиту | pytest 188 passed; коммит по подтверждению владельца, push и PR не выполнялись |
| 2026-12-27 | #19 | releaser (perplexity) | блокировано | коммит не создан: текст Yours Score изменён на Your Score вне агента, 2 теста падают (186 passed); ждёт решения владельца |
| 2026-12-27 | #19 | releaser (perplexity) | готово к коммиту | владелец выбрал Your Score, тесты обновлены, pytest 188 passed; push и PR не выполнялись |
| 2026-12-27 | #19 | developer (perplexity) | готово | VERSION 1.0 -> 1.1 по решению владельца |
| 2026-12-27 | #19 | docs (perplexity) | готово | сверка с кодом: версия 1.1 и Game Over в обоих README, #19 убран из открытых задач GIGACODE.md, убран лишний перенос в README.ru.md |
| 2026-12-27 | #19 | releaser (perplexity) | готово к коммиту | версия 1.1 и документация, pytest 188 passed; коммит и push ветки по подтверждению владельца, PR не создан |
| 2026-12-27 | #28 | planner (perplexity) | готово | план: Esc из игры в настройки, «До следующего уровня» на местах 9–10, тест-кейсы; код не менялся; ждёт подтверждения ветки |
| 2026-12-27 | #28 | tester (perplexity) | готово | tests/test_progress.py и tests/test_escape.py: до реализации 22 теста падали, 189 passed |
| 2026-12-27 | #28 | developer (perplexity) | готово | rows_to_next_level, места 9–10 на панели, Esc из игры и паузы на экран настроек |
| 2026-12-27 | #28 | tester (perplexity) | готово | pytest 211 passed; отрисовка панели без окна; ждёт ручной проверки |
| 2026-12-27 | #28 | reviewer (perplexity) | готово | ручная проверка владельца пройдена; одобрено, критичных и важных замечаний нет |
| 2026-12-27 | #28 | security (perplexity) | готово | нет секретов, личных данных, локальных путей, сетевого кода и новых зависимостей |
| 2026-12-27 | #28 | docs (perplexity) | готово | README.md и README.ru.md: Esc в игре и прогресс до уровня |
| 2026-12-27 | #28 | releaser (perplexity) | готово к коммиту | pytest 211 passed, VERSION не менялась; push и PR не выполнялись |
| 2026-12-27 | #10 | planner (perplexity) | готово | план i18n, тест-кейсы и замер ширины надписей; код не менялся; ждёт подтверждения |
| 2026-12-27 | #10 | planner (perplexity) | готово | в план внесены решения владельца и формат хранения; шрифты вынесены в #31; ждёт перехода к тестам |
| 2026-12-27 | #10 | tester (perplexity) | готово | tests/test_i18n.py и обновлён test_panel.py; до реализации тесты падают |
| 2026-12-27 | #10 | developer (perplexity) | готово | tr() с запасным английским, tetrix_i18n.json (6 языков), выбор языка в настройках, сохранение, подбор кегля |
| 2026-12-27 | #10 | tester (perplexity) | готово | pytest 270 passed; отрисовка без окна на 6 языках; ждёт ручной проверки |
| 2026-12-27 | #10 | developer (perplexity) | готово | ru next_shape изменён по замечанию владельца; ручная проверка продолжается |
| 2026-12-27 | #10 | developer (perplexity) | готово | по замечанию владельца окно игры не меньше 700x650, поле по центру; 300 тестов прошли в облачной копии, локальный запуск был недоступен; ждёт ручной проверки |
| 2026-12-27 | #10 | reviewer (perplexity) | готово | ручная проверка владельца пройдена; одобрено, критичных и важных замечаний нет |
| 2026-12-27 | #10 | security (perplexity) | готово | нет секретов, личных данных, локальных путей, сетевого кода и новых зависимостей |
| 2026-12-27 | #10 | docs (perplexity) | готово | README.md, README.ru.md, GIGACODE.md: языки, размер окна, открытые задачи |
| 2026-12-27 | #10 | releaser (perplexity) | готово к коммиту | версия 1.2, pytest 300 passed; коммит по подтверждению владельца, push и PR не выполнялись |
| 2027-01-02 | #33 | planner (perplexity) | готово | план ООП и MVC по образцу MineSweeper: 19 модулей, таблица переноса, 33 характеризующих теста; pytest 300 passed; код не менялся, ждёт согласования архитектуры |
| 2027-01-02 | #33 | planner (perplexity) | готово | архитектура согласована владельцем: дерево модулей, оптимизации отрисовки отдельным этапом, найденные ошибки отдельными issues |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 1: 36 тестов текущего поведения (кадр игры, меню, форматы файлов) до правок кода; pytest 336 passed |
| 2027-01-02 | #33 | developer (perplexity) | готово | этап 1: из tetrix.py удалены неиспользуемые константы, импорты и ветки без config; поведение не менялось |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 1: pytest 336 passed; кадры меню, игры и 12 случайных партий до и после совпали; ждёт ручной проверки; осталось: этапы 2-6 |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 1 принят владельцем после ручной проверки |
| 2027-01-02 | #33 | developer (perplexity) | готово | этап 2: в model/ вынесены Settings, SettingsStore, HighscoreStore, Translator, ScreenLimits, GameLayout, SlotCursor; словарь config и глобальные переводы убраны |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 2: тесты переведены на новые классы, добавлена проверка model без pygame; pytest 337 passed; 10 сеансов меню и игры совпали с 1.2 по кадрам и файлам; ждёт ручной проверки; осталось: этапы 3-6 |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 2 применён в рабочем каталоге проекта, Windows, Python 3.12.10: pytest 337 passed; дальше работа идёт локально; ждёт ручной проверки |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 2 принят владельцем после ручной проверки |
| 2027-01-02 | #33 | developer (perplexity) | готово | этап 3: в model/ вынесены Piece, Board, GameRules, Game; игровой цикл tetrix.py работает через Game |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 3: pytest 360 passed (Windows, Python 3.12.10); 10 сеансов меню и игры совпали с 1.2 по кадрам и файлам; ждёт ручной проверки; осталось: этапы 4-6 |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 3 принят владельцем |
| 2027-01-02 | #33 | developer (perplexity) | готово | этап 4: созданы view/ (TextPainter, SettingsView, GameView) и controller/ (Action, SettingsController, GameController, GameOverController, App); tetrix.py стал точкой входа, VERSION осталась в нём |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 4: pytest 363 passed (Windows, Python 3.12.10), ruff без замечаний; 10 сеансов меню и игры совпали с 1.2 по кадрам и файлам; ждёт ручной проверки; осталось: этапы 5-6 |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 4 принят владельцем; уточнение: «ruff без замечаний» относится к набору правил CI (E9,F63,F7,F82) |
| 2027-01-02 | #33 | developer (perplexity) | готово | этап 5: вертикали сетки рисуются один раз за кадр, TextPainter хранит созданные шрифты |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 5: добавлен tests/test_drawing.py, pytest 366 passed (Windows, Python 3.12.10), ruff по правилам CI без замечаний; 10 сеансов совпали с 1.2 по кадрам и файлам; отрисовка кадра без реального экрана 13,54 -> 2,00 мс (10x20) и 27,47 -> 3,06 мс (30x40); ждёт ручной проверки; осталось: этап 6 |
| 2027-01-02 | #33 | tester (perplexity) | готово | этап 5 принят владельцем |
| 2027-01-02 | #33 | reviewer (perplexity) | готово | этап 6: критичных замечаний нет; model без pygame, циклических импортов и изменяемых глобальных переменных нет; стилевые замечания ruff вне правил CI оставлены |
| 2027-01-02 | #33 | security (perplexity) | готово | этап 6: секретов, личных данных, локальных путей, сетевого кода и новых зависимостей нет |
| 2027-01-02 | #33 | docs (perplexity) | готово | этап 6: GIGACODE.md, AGENTS.md, оба README, GUIDE, ROLES и роли planner, developer, tester, reviewer, docs приведены к структуре model/view/controller; список задач заменён ссылкой на issues; pytest 366 passed; ждёт проверки владельцем; осталось: VERSION 2.0, коммит, PR, релиз |
| 2027-01-02 | #33 | docs (perplexity) | готово | этап 6 принят владельцем |
| 2027-01-02 | #33 | releaser (perplexity) | готово к коммиту | VERSION 2.0 в tetrix.py и обоих README; pytest 366 passed, ruff по правилам CI без замечаний; тексты коммита и PR подготовлены, коммит и PR выполняет владелец |
| 2027-01-02 | #37 | planner (perplexity) | готово | план экрана настроек в стиле MineSweeper, 13 тест-кейсов, макет; PR по #33 отложен до выпуска 2.0; ждёт согласования владельцем |
| 2027-01-02 | #37 | planner (perplexity) | готово | план согласован владельцем: без строки «Тема» (переходит в #36), шрифт меню Arial |
| 2027-01-02 | #37 | developer (perplexity) | готово | новый экран настроек 640x480: значения между «<» и «>», общая подсказка, Shift x10, щелчки мышью; строки on, off, hint на шести языках |
| 2027-01-02 | #37 | tester (perplexity) | готово | добавлен tests/test_settings_screen.py, тесты старого вида меню удалены; pytest 397 passed, ruff по правилам CI без замечаний; игровой экран в 10 сеансах совпал с версией до правки; ждёт ручной проверки |
| 2027-01-02 | #37 | docs (perplexity) | готово | в обоих README обновлены вид экрана настроек и управление |
| 2027-01-02 | #37 | tester (perplexity) | готово | экран настроек принят владельцем после ручной проверки |
| 2027-01-02 | #37 | reviewer (perplexity) | готово | критичных замечаний нет; границы model, view и controller соблюдены; критерий «цвета из темы» переходит в #36 |
| 2027-01-02 | #37 | security (perplexity) | готово | секретов, личных данных, локальных путей, сетевого кода и новых зависимостей нет |
| 2027-01-02 | #37 | releaser (perplexity) | готово к коммиту | pytest 397 passed; текст коммита подготовлен, коммит и отправку выполняет владелец; PR отложен до выпуска 2.0 |
