# TetriX

Игра Тетрис на Python и pygame.

[English version](README.md)

Версия: 1.2

## Описание

Классический Тетрис на поле 10×20 с 7 стандартными фигурами (S, Z, I, O, J, L, T). Прогрессивная сложность через уровни, система очков за очищенные ряды и hard drop, пауза по клавише, сохранение рекорда.

## Возможности

- 7 классических фигур Тетриса с вращением
- Предпросмотр следующей фигуры
- Очки: 100/300/500/800 за 1/2/3/4 ряда сразу
- Hard drop: 2 очка за каждый пропущенный ряд
- Уровни: +1 уровень за каждые 5 очищенных рядов
- Скорость падения растёт с уровнем
- Пауза по клавише `P`
- «Game Over!» и итоговый счёт держатся на игровом поле до 30 секунд или до нажатия клавиши (первые 0,5 с нажатия не считаются)
- Сохранение рекорда в `tetrix_highscore.json`
- **Экран настроек** перед запуском игры
- **Шесть языков интерфейса:** английский (по умолчанию), русский, французский, немецкий, испанский, итальянский
- **Настраиваемые параметры:**
  - `block_size` (15–60, шаг 5) — размер клетки
  - `board_width` (5–30) — ширина поля
  - `board_height` (10–40) — высота поля
  - `show_grid` (True/False) — показывать сетку
  - `language` (en, ru, fr, de, es, it) — язык интерфейса
  - `fall_speed` (0.10–1.00) — базовая скорость
  - `level_speed_step` (0.01–0.10) — шаг скорости
  - `min_fall_speed` (0.01–0.10) — минимальная скорость
  - `rows_per_level` (3–15) — рядов для уровня
  - `hard_drop_points` (1–10) — очки за hard drop
  - `line_scores` [100, 300, 500, 800] — очки за ряды
- Настройки сохраняются в `tetrix_config.json`
- Контроль размера окна: автоматическое уменьшение block_size при нехватке экрана

## Требования

- Python 3.12
- pygame

## Установка и запуск

```
pip install -r requirements.txt
python tetrix.py
```

Экран настроек показывает параметры таблицей из названий и значений, `show_grid` — квадратом с галочкой. Подсказка, как менять значение, видна только у выбранной строки.

## Управление

### Экран настроек
| Клавиша | Действие |
|---------|----------|
| ↑ / ↓ | Выбрать поле |
| ← / → | Изменить значение или язык |
| Space | Переключить show_grid (чекбокс) |
| Enter / KP_Enter | Запустить игру |
| Escape | Выйти |
| Клик мыши по кнопке | Запустить игру |

### В игре
| Клавиша | Действие |
|---------|----------|
| ← | Двигать влево |
| → | Двигать вправо |
| ↑ | Поворот фигуры |
| ↓ | Двигать вниз |
| Пробел | Hard drop (мгновенное падение) |
| P | Пауза / Возобновить |
| Escape | Выйти на экран настроек (рекорд сохраняется) |
| Любая клавиша на Game Over | Вернуться в настройки |

## Рекорд

Лучший счёт хранится в файле `tetrix_highscore.json` (рядом с `tetrix.py`).
Файл обновляется при проигрыше и при закрытии окна.
На панели отображается `max(high_score, текущий_счёт)`.

## Настройки

Настройки сохраняются в `tetrix_config.json` (рядом с `tetrix.py`) при запуске игры и при выходе из настроек. Язык сохраняется сразу после смены.
При отсутствии файла или ошибке используются значения по умолчанию.

### Параметры

| Параметр | Тип | По умолчанию | Диапазон | Где менять |
|----------|-----|-------------|----------|------------|
| `block_size` | int | 30 | 15–60 | Экран (шаг 5) |
| `board_width` | int | 10 | 5–30 | Экран |
| `board_height` | int | 20 | 10–40 | Экран |
| `show_grid` | bool | True | True/False | Экран (Space) |
| `language` | str | "en" | en, ru, fr, de, es, it | Экран |
| `fall_speed` | float | 0.45 | 0.10–1.00 | Только файл |
| `level_speed_step` | float | 0.05 | 0.01–0.10 | Только файл |
| `min_fall_speed` | float | 0.05 | 0.01–0.10 | Только файл |
| `rows_per_level` | int | 5 | 3–15 | Только файл |
| `hard_drop_points` | int | 2 | 1–10 | Только файл |
| `line_scores` | list | [100, 300, 500, 800] | 4 положительных int | Только файл |

### Языки

Переводы лежат в `tetrix_i18n.json` (рядом с `tetrix.py`, UTF-8): код языка, идентификатор надписи, текст. Если файла или перевода нет, показывается английский текст. Название TetriX не переводится. Надпись, которая не помещается в своё место, выводится меньшим шрифтом.

### Контроль размера окна

Окно игры не меньше 700×650, чтобы помещались все надписи. Маленькое поле стоит по центру отведённого ему места. При крупном блоке окно может быть выше, чтобы помещалась следующая фигура.

При запуске проверяется размер экрана. Если окно не помещается, `block_size` автоматически уменьшается.
Предупреждение жёлтым показывается, если окно всё ещё превышает размер экрана.

## Игровая панель

Весь текст панели выводит `draw_slot_text`. Места 1–8 заняты счётом, уровнем и рядами, на местах 9–10 «To next level» и число рядов до следующего уровня, на месте 11 «Next Shape» и следующая фигура по центру под надписью. Вызов без номера занимает следующее место, вызов после места 10 даёт `ValueError`. Указатель сбрасывается в каждом кадре. Заголовок «TetriX» вне нумерации. «Paused» выводится по центру игрового поля.

## Функции

### Логика (без pygame)

| Функция | Назначение |
|---------|------------|
| `line_clear_score(cleared, config)` | Очки за очистку N рядов сразу (0 при cleared=0) |
| `hard_drop_score(cells, config)` | Очки за hard drop (ряды × hard_drop_points) |
| `calculate_level(total_cleared_rows, config)` | Текущий уровень: 1 + ряды // rows_per_level |
| `rows_to_next_level(total_cleared_rows, config)` | Сколько рядов осталось до следующего уровня |
| `calculate_fall_speed(level, config)` | Интервал падения для уровня |
| `read_highscore(filepath)` | Считать рекорд из JSON (0 при ошибке) |
| `save_highscore(score, filepath)` | Сохранить рекорд, если `score > current` |
| `toggle_paused(paused)` | Переключить паузу |
| `advance_fall_time(paused, fall_time, delta_ms)` | Таймер падения (0 на паузе) |
| `create_grid(locked_positions, config)` | Построить поле из зафиксированных фигур |
| `convert_shape_form(shape)` | Преобразовать фигуру в координаты на экране |
| `valid_space(shape, grid, config)` | Проверить, можно ли двигать фигуру в позицию |
| `check_lost(positions)` | True, если фигура достигла верхнего ряда |
| `get_shape(config)` | Сгенерировать случайную фигуру сверху |
| `clear_rows(grid, locked)` | Удалить полные ряды, сдвинуть блоки вниз, вернуть число |
| `load_config(path)` | Загрузить конфиг из JSON (DEFAULT_CONFIG при ошибке) |
| `save_config(config, path)` | Сохранить конфиг в JSON |
| `validate_config(raw)` | Валидация с откатом к DEFAULT_CONFIG |
| `recalculate_derived(config)` | Пересчёт производных величин |
| `get_default_config()` | Копия DEFAULT_CONFIG для тестов |
| `toggle_setting(config, key)` | Переключить bool-значение |
| `adjust_setting(config, key, direction)` | Изменить значение (value + direction × step, clamp) |
| `max_block_size(screen_w, screen_h, cols, rows)` | Максимальный блок для экрана |
| `get_screen_size(screen_info)` | Размер экрана из pygame.display.Info() |
| `clamp_config_to_screen(config, screen_w, screen_h)` | Уменьшить block_size если не помещается |
| `move_selection(index, direction, count)` | Циклическая прокрутка |
| `tr(key)` | Строка на выбранном языке, иначе английская |
| `load_translations(path)` | Загрузить переводы из JSON |
| `set_language(code)` | Выбрать язык (неизвестный код — "en") |
| `fit_font_size(measure, text, max_width, size, min_size)` | Кегль, при котором надпись помещается |
| `overlay_width(config)` | Ширина надписей паузы и конца игры |
| `change_setting(config, key, direction, path)` | Изменить настройку; язык сразу сохранить |
| `resolve_slot(pointer, slot, count, reserved)` | Номер места и новый указатель |
| `slot_position(slot, origin, step)` | Координаты места |
| `SlotCursor` | Указатель мест: `take([slot])`, `reset()` |
| `center_in_rect(size, rect)` | Центрировать объект в прямоугольнике |
| `preview_area(x, y, label_width, block_size)` | Область следующей фигуры под надписью |
| `shape_offset(form, block_size, area)` | Центрировать занятые клетки фигуры |
| `pause_position(size, field)` | Позиция «Paused» на игровом поле |
| `settings_field_positions(slot, top)` | Позиции названия и значения в строке настроек |
| `settings_hint_key(selected, fields)` | Ключ подсказки для выбранной строки |
| `game_over_finished(elapsed_ms, key_pressed)` | Пора ли убрать надпись Game Over |
| `wait_game_over()` | Держит Game Over до 30 с или до нажатия клавиши |

### Отрисовка (только pygame)

| Функция | Назначение |
|---------|------------|
| `draw_text_middle(surface, text, size, color[, text_y, config])` | Текст по центру игрового поля (без config по центру экрана) |
| `draw_grid(surface, row, col[, config])` | Рисуем линии сетки (если show_grid=True) |
| `draw_window(surface, grid[, config])` | Очистить экран, нарисовать заголовок и ячейки |
| `draw_next_shape(surface, shape[, config])` | Предпросмотр следующей фигуры |
| `draw_pause_overlay(surface[, config])` | Надпись «Paused» по центру игрового поля |
| `draw_slot_text(surface, text, font, cursor, origin, step[, slot, color])` | Надпись на пронумерованном месте |
| `draw_checkbox(surface, xy, checked, color)` | Квадрат с галочкой |
| `draw_score(surface, score, level, lines, high_score, to_next[, config])` | Панель: счёт, уровень, ряды, рекорд, прогресс |
| `draw_settings_screen(surface, config, selected_index, screen_w, screen_h)` | Экран настроек |
| `draw_title(surface, xy[, center_x])` | Заголовок TetriX |
| `fit_font(text, size, max_width[, bold, italic])` | Шрифт под ширину надписи |
| `place_font(key, font)` | Шрифт надписи по её месту |

## Тесты

Запуск всех тестов через pytest:

```
pytest
```

Тестируются только чистые функции логики (без pygame). Работа с файлами — через `tmp_path`.

## Структура проекта

```
tetrix.py          # Код игры (логика + отрисовка)
tetrix_i18n.json   # Переводы надписей
tests/             # Тесты pytest
docs/              # Журнал задач и документация
GIGACODE.md        # Правила и стандарты проекта
AGENTS.md          # Точка входа для Perplexity и других агентов
requirements.txt   # Зависимости для запуска
requirements-dev.txt # Зависимости для разработки (включая pytest)
pytest.ini         # Настройки pytest
```
