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
