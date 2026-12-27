#!/usr/bin/env python3
import copy
import functools
import json
import math
import os
import random
import sys

import pygame

"""
Tetrix is a yet another clone of Tetris game with some modifications.
10 x 20 square grid (10 columns, 20 rows) can be changed by changing board_size and block_size parameters
shapes: S, Z, I, O, J, L, T shapes are represented in order by 0 - 6, square shape_size x shape_size
"""

pygame.font.init()

# SETTINGS SCREEN
SETTINGS_WIN_W = 700
SETTINGS_WIN_H = 650
SCREEN_MARGIN = 50
SETTINGS_NAME_X = 210    # колонка названий
SETTINGS_VALUE_X = 410   # колонка значений
SETTINGS_HINT_X = 515    # подсказка справа от выбранной строки
SETTINGS_SLOT_STEP = 45  # шаг строк таблицы, px
CHECKBOX_SIZE = 20
GAME_OVER_TIMEOUT_MS = 30000   # сколько держать надпись конца игры
GAME_OVER_KEY_GUARD_MS = 500   # клавиши сразу после проигрыша не считаются
START_BUTTON_RECT = None  # инициализируется после pygame.init()

# GLOBALS CONSTANT and VARS
PROGRAM_NAME = "TetriX"
VERSION = "1.2"  # <major>.<minor>, совпадает с тегом v<VERSION>
BLOCK_SIZE = 30
BOARD_SIZE = (10, 20)
EMPTY = (0, 0, 0)
PAUSE_TEXT_COLOR = (255, 255, 255)

# ИГРОВАЯ ПАНЕЛЬ: места для надписей
PANEL_SLOTS = 10       # места 1..10 для текста
NEXT_SHAPE_SLOT = 11   # место под следующую фигуру
PANEL_SLOT_STEP = 37   # шаг между местами, px
PREVIEW_CELLS = 4      # сторона области следующей фигуры, клеток
PANEL_LABEL_COLOR = (255, 255, 255)
PANEL_VALUE_COLOR = (255, 255, 0)

# I18N: языки и подгонка надписей
I18N_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tetrix_i18n.json"
)  # файл переводов
DEFAULT_LANGUAGE = "en"
LANGUAGES = {  # код: самоназвание, не переводится
    "en": "English", "ru": "Русский", "fr": "Français",
    "de": "Deutsch", "es": "Español", "it": "Italiano",
}
MIN_FONT_SIZE = 12
PANEL_TEXT_WIDTH = 290       # от колонки панели до правого края окна
OVERLAY_TEXT_WIDTH = 390     # пауза и конец игры при поле по умолчанию
LANGUAGE_VALUE_WIDTH = 85    # название языка внутри рамки выбора
# id: (кегль, bold, italic, ширина места, px)
TEXT_PLACES = {
    "settings": (40, True, False, 680),
    "block_size": (24, False, False, 195),
    "board_width": (24, False, False, 195),
    "board_height": (24, False, False, 195),
    "show_grid": (24, False, False, 195),
    "language": (24, False, False, 195),
    "start_game": (40, True, False, 290),
    "hint_select": (18, False, False, 180),
    "hint_change": (18, False, False, 180),
    "hint_toggle": (18, False, False, 180),
    "hint_start": (18, False, False, 180),
    "hint_quit": (18, False, False, 180),
    "warning_screen": (18, False, False, 690),
    "high_score": (30, True, True, PANEL_TEXT_WIDTH),
    "your_score": (30, True, True, PANEL_TEXT_WIDTH),
    "level": (30, True, True, PANEL_TEXT_WIDTH),
    "lines": (30, True, True, PANEL_TEXT_WIDTH),
    "to_next_level": (30, True, True, PANEL_TEXT_WIDTH),
    "next_shape": (30, True, True, PANEL_TEXT_WIDTH),
    "paused": (60, True, False, OVERLAY_TEXT_WIDTH),
    "game_over": (60, True, False, OVERLAY_TEXT_WIDTH),
}

# ОКНО ИГРЫ: не меньше, чем нужно надписям
MIN_FIELD_AREA_W = 300   # место под поле по ширине: окно не уже 700
MIN_GAME_WIN_H = 650
PANEL_FIXED_H = 530      # высота панели без следующей фигуры

# SCORING
LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}  # очки за 1/2/3/4 ряда сразу
HARD_DROP_POINTS = 2  # очков за каждую клетку при hard drop
HIGHSCORE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tetrix_highscore.json"
)  # файл рекорда

# SPEED and LEVELS
ROWS_PER_LEVEL = 5
FALL_SPEED = 0.45
LEVEL_SPEED_STEP = 0.05
MIN_FALL_SPEED = 0.05

# SCREEN SIZE
play_width = BOARD_SIZE[0] * BLOCK_SIZE   # meaning 10 * 30 = 00  # meaning 300 // 10 = 30 width per block
play_height = BOARD_SIZE[1] * BLOCK_SIZE  # meaning 600 // 20 = 30 height per block

s_width = play_width + 400
s_height = play_height + 50

#top_left_x = (s_width - play_width) // 2
top_left_x = 50
top_left_y = (s_height - play_height) // 2

title_xy = (top_left_x + play_width + top_left_x, 10)
dashb_xy = (title_xy[0] + 10, title_xy[1] + 100)

# CONFIG
CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tetrix_config.json"
)

DEFAULT_CONFIG = {
    "block_size": 30,
    "board_width": 10,
    "board_height": 20,
    "show_grid": True,
    "language": DEFAULT_LANGUAGE,
    "fall_speed": 0.45,
    "level_speed_step": 0.05,
    "min_fall_speed": 0.05,
    "rows_per_level": 5,
    "hard_drop_points": 2,
    "line_scores": [100, 300, 500, 800],
}

_CONFIG_RANGES = {
    "block_size": (int, 15, 60),
    "board_width": (int, 5, 30),
    "board_height": (int, 10, 40),
    "show_grid": (bool, None, None),
    "language": (str, None, None),
    "fall_speed": (float, 0.10, 1.00),
    "level_speed_step": (float, 0.01, 0.10),
    "min_fall_speed": (float, 0.01, 0.10),
    "rows_per_level": (int, 3, 15),
    "hard_drop_points": (int, 1, 10),
    "line_scores": (list, None, None),
}

# STRINGS
STRINGS = {
    "en": {
        "settings": "Settings",
        "block_size": "Block Size",
        "board_width": "Board Width",
        "board_height": "Board Height",
        "show_grid": "Show Grid",
        "language": "Language",
        "start_game": "Start Game",
        "hint_select": "Up/Down Select",
        "hint_change": "Left/Right Change",
        "hint_toggle": "Space Toggle",
        "hint_start": "Enter Start",
        "hint_quit": "Esc Quit",
        "warning_screen": "Warning: window may not fit on screen",
        "high_score": "High Score",
        "your_score": "Your Score",
        "level": "Current Level",
        "lines": "Lines cleared",
        "to_next_level": "To next level",
        "next_shape": "Next Shape",
        "paused": "Paused",
        "game_over": "Game Over!",
    },
}


TRANSLATIONS = {}  # переводы из I18N_PATH
CURRENT_LANGUAGE = DEFAULT_LANGUAGE


def load_translations(path=I18N_PATH) -> dict:
    """Загружает переводы в TRANSLATIONS. Негодный файл и значения пропускаются."""
    TRANSLATIONS.clear()
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return TRANSLATIONS
    if not isinstance(data, dict):
        return TRANSLATIONS
    for code, texts in data.items():
        if isinstance(texts, dict):
            TRANSLATIONS[code] = {
                key: value for key, value in texts.items()
                if isinstance(value, str) and value.strip()
            }
    return TRANSLATIONS


def set_language(code) -> str:
    """Выбирает язык. Неизвестный код заменяется английским."""
    global CURRENT_LANGUAGE
    known = isinstance(code, str) and code in LANGUAGES
    CURRENT_LANGUAGE = code if known else DEFAULT_LANGUAGE
    return CURRENT_LANGUAGE


def tr(key: str) -> str:
    """Строка на выбранном языке, иначе английская. Для неизвестного ключа — key."""
    for code in (CURRENT_LANGUAGE, DEFAULT_LANGUAGE):
        if key in TRANSLATIONS.get(code, {}):
            return TRANSLATIONS[code][key]
    return STRINGS["en"].get(key, key)


def fit_font_size(measure, text: str, max_width: int, size: int,
                  min_size: int = MIN_FONT_SIZE) -> int:
    """Наибольший кегль не выше size, при котором text не шире max_width."""
    while size > min_size and measure(text, size) > max_width:
        size -= 1
    return size


@functools.lru_cache(maxsize=256)
def _fitted_size(text, size, max_width, bold, italic):
    def measure(value, candidate):
        font = pygame.font.SysFont('comicsans', candidate, bold=bold, italic=italic)
        return font.size(value)[0]

    return fit_font_size(measure, text, max_width, size)


def fit_font(text: str, size: int, max_width: int, bold=False, italic=False):
    """Шрифт, которым text помещается в max_width."""
    fitted = _fitted_size(text, size, max_width, bold, italic)
    return pygame.font.SysFont('comicsans', fitted, bold=bold, italic=italic)


def place_font(key: str, font):
    """font, если надпись key помещается в своё место, иначе шрифт меньше."""
    size, bold, italic, width = TEXT_PLACES[key]
    if font.size(tr(key))[0] <= width:
        return font
    return fit_font(tr(key), size, width, bold, italic)


def overlay_width(config: dict) -> int:
    """Ширина надписи по центру поля, при которой она не выходит за окно."""
    return max(config["play_width"], MIN_FIELD_AREA_W) + 90


# SETTINGS_FIELDS
SETTINGS_FIELDS = [
    ("block_size", 5, 15, 60),       # (key, step, min, max)
    ("board_width", 1, 5, 30),
    ("board_height", 1, 10, 40),
    ("show_grid", None, None, None), # чекбокс
    ("language", None, None, None),  # выбор из LANGUAGES
]

# SHAPE FORMATS
S = [['.....',
      '.....',
      '..00.',
      '.00..',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '...0.',
      '.....']]

Z = [['.....',
      '.....',
      '.00..',
      '..00.',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '.0...',
      '.....']]

I = [['..0..',
      '..0..',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '0000.',
      '.....',
      '.....',
      '.....']]

O = [['.....',
      '.....',
      '.00..',
      '.00..',
      '.....']]

J = [['.....',
      '.0...',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..00.',
      '..0..',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '...0.',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '.00..',
      '.....']]

L = [['.....',
      '...0.',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..0..',
      '..00.',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '.0...',
      '.....'],
     ['.....',
      '.00..',
      '..0..',
      '..0..',
      '.....']]

T = [['.....',
      '..0..',
      '.000.',
      '.....',
      '.....'],
     ['.....',
      '..0..',
      '..00.',
      '..0..',
      '.....'],
     ['.....',
      '.....',
      '.000.',
      '..0..',
      '.....'],
     ['.....',
      '..0..',
      '.00..',
      '..0..',
      '.....']]

shapes = [S, Z, I, O, J, L, T]
shape_colors = [(0, 255, 0), (255, 0, 0), (0, 255, 255), (255, 255, 0), (255, 165, 0), (0, 0, 255), (128, 0, 128)]
# index 0 - 6 represent shape
shape_size = len(shapes[0][0])


class Piece:
    rows = 20  # y
    columns = 10  # x

    def __init__(self, column, row, shape):
        self.x = column
        self.y = row
        self.shape = shape
        self.color = shape_colors[shapes.index(shape)]
        self.rotation = 0  # number from 0-3


def line_clear_score(cleared: int, config: dict) -> int:
    if cleared < 1 or cleared > 4:
        return 0
    return config["line_scores"][cleared - 1]


def hard_drop_score(cells: int, config: dict) -> int:
    return max(cells, 0) * config["hard_drop_points"]


def calculate_level(total_cleared_rows: int, config: dict) -> int:
    return 1 + total_cleared_rows // config["rows_per_level"]


def rows_to_next_level(total_cleared_rows: int, config: dict) -> int:
    """Сколько рядов осталось очистить до следующего уровня."""
    per_level = config["rows_per_level"]
    return per_level - total_cleared_rows % per_level


def calculate_fall_speed(level: int, config: dict) -> float:
    speed = config["fall_speed"] - (level - 1) * config["level_speed_step"]
    return max(speed, config["min_fall_speed"])


def read_highscore(filepath=HIGHSCORE_FILE):
    """Считывает рекорд из JSON-файла. При отсутствии или повреждении возвращает 0."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return 0
        value = data.get("high_score")
        if not isinstance(value, int) or isinstance(value, bool):
            return 0
        if value < 0:
            return 0
        return value
    except (FileNotFoundError, json.JSONDecodeError, ValueError, TypeError, OSError):
        return 0


def save_highscore(score, filepath=HIGHSCORE_FILE):
    """Сохраняет рекорд, только если новый счёт выше текущего."""
    current = read_highscore(filepath)
    if score > current:
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump({"high_score": score}, f)
        except OSError:
            pass


def toggle_paused(paused):
    """Переключает состояние паузы."""
    return not paused


def advance_fall_time(paused, fall_time, delta_ms):
    """На паузе возвращает 0, иначе fall_time + delta_ms."""
    if paused:
        return 0.0
    return fall_time + delta_ms


def validate_config(raw: dict) -> dict:
    """Возвращает валидированный конфиг с откатом к DEFAULT_CONFIG."""
    result = dict(DEFAULT_CONFIG)
    for key, default in DEFAULT_CONFIG.items():
        if key not in raw:
            continue
        value = raw[key]
        expected_type, min_val, max_val = _CONFIG_RANGES[key]
        if key == "language":
            if isinstance(value, str) and value in LANGUAGES:
                result[key] = value
            continue
        # bool не считается int/float, но обрабатывается отдельно
        if expected_type == bool:
            if isinstance(value, bool):
                result[key] = value
            continue
        if isinstance(value, bool):
            continue
        # None, NaN, inf
        if value is None:
            continue
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            continue
        if key == "line_scores":
            # особая проверка: list длины 4 из int > 0
            if not isinstance(value, list) or len(value) != 4:
                continue
            if not all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in value):
                continue
            result[key] = value
            continue
        # Проверка типа
        if expected_type == int:
            if not isinstance(value, int):
                continue
            if not (min_val <= value <= max_val):
                continue
        elif expected_type == float:
            if not isinstance(value, (int, float)):
                continue
            value = float(value)
            if not (min_val <= value <= max_val):
                continue
        result[key] = value
    return result


def load_config(path=CONFIG_PATH) -> dict:
    """Загружает конфиг из JSON-файла. При ошибке возвращает deepcopy(DEFAULT_CONFIG)."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return copy.deepcopy(DEFAULT_CONFIG)
        return validate_config(data)
    except (FileNotFoundError, json.JSONDecodeError, ValueError, TypeError, OSError):
        return copy.deepcopy(DEFAULT_CONFIG)


def save_config(config: dict, path=CONFIG_PATH) -> None:
    """Сохраняет конфиг (только ключи DEFAULT_CONFIG) в JSON."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({k: config[k] for k in DEFAULT_CONFIG}, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def get_default_config() -> dict:
    """Возвращает копию DEFAULT_CONFIG для удобства тестов."""
    import copy
    return copy.deepcopy(DEFAULT_CONFIG)


def recalculate_derived(config: dict) -> dict:
    """Пересчитывает производные величины. Возвращает новый dict, исходный не меняется."""
    result = dict(config)
    bw = config["board_width"]
    bh = config["board_height"]
    bs = config["block_size"]
    result["BOARD_SIZE"] = (bw, bh)
    result["play_width"] = bw * bs
    result["play_height"] = bh * bs
    area_w = max(result["play_width"], MIN_FIELD_AREA_W)
    result["s_width"] = area_w + 400
    result["s_height"] = max(result["play_height"] + 50, MIN_GAME_WIN_H,
                             PANEL_FIXED_H + PREVIEW_CELLS * bs)
    result["top_left_x"] = 50 + (area_w - result["play_width"]) // 2
    result["top_left_y"] = (result["s_height"] - result["play_height"]) // 2
    result["title_xy"] = (area_w + 100, 10)  # панель правее места под поле
    result["dashb_xy"] = (result["title_xy"][0] + 10, result["title_xy"][1] + 100)
    result["Piece_rows"] = bh
    result["Piece_columns"] = bw
    return result


def toggle_setting(config, key: str) -> dict:
    """Переключает bool-значение. Возвращает новый dict."""
    if isinstance(config, dict):
        config_dict = config
    else:
        config_dict = vars(config)
    if key not in config_dict:
        return dict(config_dict)
    result = dict(config_dict)
    result[key] = not result[key]
    return result


def adjust_setting(config, key: str, direction: int) -> dict:
    """Изменяет значение на direction * step, clamp к [min, max]. Без округления."""
    if isinstance(config, dict):
        config_dict = config
    else:
        config_dict = vars(config)
    if key not in config_dict:
        return dict(config_dict)
    result = dict(config_dict)
    if key == "language":
        codes = list(LANGUAGES)
        index = codes.index(result[key]) if result[key] in codes else 0
        result[key] = codes[(index + direction) % len(codes)]
        return result
    for field in SETTINGS_FIELDS:
        if field[0] == key:
            step, min_val, max_val = field[1], field[2], field[3]
            if step is None:
                # bool — через toggle_setting
                return toggle_setting(result, key)
            value = result[key]
            new_value = value + direction * step
            new_value = max(min_val, min(new_value, max_val))
            result[key] = new_value
            break
    return result


def change_setting(config: dict, key: str, direction: int, path=None) -> dict:
    """Меняет настройку. Язык сразу применяется и сохраняется."""
    result = adjust_setting(config, key, direction)
    if key == "language":
        set_language(result[key])
        save_config(result, path or CONFIG_PATH)
    return result


def max_block_size(screen_w: int, screen_h: int, cols: int, rows: int) -> int:
    """Максимальный размер блока, чтобы окно поместилось на экран."""
    max_block = min(
        (screen_w - 400 - SCREEN_MARGIN) // cols,
        (screen_h - 50 - SCREEN_MARGIN) // rows,
    )
    return max(max_block, 15)


def get_screen_size(screen_info) -> tuple:
    """Возвращает (current_w, current_h) из pygame.display.Info()."""
    return (screen_info.current_w, screen_info.current_h)


def clamp_config_to_screen(config: dict, screen_w: int, screen_h: int) -> dict:
    """Если окно не помещается, уменьшает block_size. Возвращает новый dict."""
    derived = recalculate_derived(config)
    if derived["s_width"] <= (screen_w - SCREEN_MARGIN) and derived["s_height"] <= screen_h:
        return dict(config)
    max_bs = max_block_size(screen_w, screen_h, config["board_width"], config["board_height"])
    # при крупных блоках высоту окна задаёт следующая фигура на панели
    panel_bs = (screen_h - SCREEN_MARGIN - PANEL_FIXED_H) // PREVIEW_CELLS
    max_bs = min(max_bs, max(panel_bs, DEFAULT_CONFIG["block_size"]))
    if config["block_size"] > max_bs:
        result = dict(config)
        result["block_size"] = max_bs
        return result
    return dict(config)


def create_grid(locked_positions: dict = None, config: dict = None) -> list:
    locked_positions = locked_positions or {}
    if config is None:
        # fallback для тестов и обратной совместимости
        cols, rows = BOARD_SIZE
    else:
        cols, rows = config["BOARD_SIZE"]
    grid = [[EMPTY] * cols for _ in range(rows)]

    for (x, y), color in locked_positions.items():
        if 0 <= x < cols and 0 <= y < rows:
            grid[y][x] = color
    return grid


def convert_shape_form(shape):
    positions = []
    form = shape.shape[shape.rotation % len(shape.shape)]

    for i, line in enumerate(form):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                positions.append((shape.x + j, shape.y + i))

    for i, pos in enumerate(positions):
        positions[i] = (pos[0] - 2, pos[1] - 4)

    return positions


def valid_space(shape, grid, config: dict = None) -> bool:
    if config is None:
        cols, rows = BOARD_SIZE
    else:
        cols, rows = config["BOARD_SIZE"]
    accepted = {(j, i) for i in range(rows) for j in range(cols) if grid[i][j] == EMPTY}
    return all(pos in accepted or pos[1] < 0 for pos in convert_shape_form(shape))


def check_lost(positions):
    for pos in positions:
        _x, y = pos
        if y < 1:
            return True
    return False


def get_shape(config):
    return Piece(config["board_width"] // 2, 0, random.choice(shapes))


def resolve_slot(pointer: int, slot=None, count: int = PANEL_SLOTS,
                 reserved: tuple = (NEXT_SHAPE_SLOT,)) -> tuple:
    """Возвращает (номер места, новый указатель).

    Без slot занимает место pointer. Явный номер 1..count переставляет
    указатель за него, место из reserved указатель не меняет.
    """
    if slot is None:
        if not 1 <= pointer <= count:
            raise ValueError(f"свободных мест нет: {pointer} из {count}")
        return pointer, pointer + 1
    if isinstance(slot, bool) or not isinstance(slot, int):
        raise ValueError(f"номер места должен быть целым: {slot!r}")
    if slot in reserved:
        return slot, pointer
    if not 1 <= slot <= count:
        raise ValueError(f"номер места вне диапазона 1..{count}: {slot}")
    return slot, slot + 1


def slot_position(slot: int, origin: tuple, step: int) -> tuple:
    """Координаты (x, y) места с номером slot."""
    x, y = origin
    return (x, y + (slot - 1) * step)


def center_in_rect(size: tuple, rect: tuple) -> tuple:
    """Левый верхний угол объекта size, отцентрированного в rect (x, y, w, h)."""
    width, height = size
    x, y, rect_w, rect_h = rect
    return (x + (rect_w - width) // 2, y + (rect_h - height) // 2)


def preview_area(x: int, y: int, label_width: int, block_size: int) -> tuple:
    """Область следующей фигуры (x, y, w, h) по центру под надписью."""
    side = PREVIEW_CELLS * block_size
    return (x + (label_width - side) // 2, y, side, side)


def shape_offset(form: list, block_size: int, area: tuple) -> tuple:
    """Начало сетки фигуры, при котором занятые клетки стоят по центру area."""
    cells = [(j, i) for i, line in enumerate(form)
             for j, cell in enumerate(line) if cell == '0']
    columns = [j for j, _ in cells]
    rows = [i for _, i in cells]
    size = ((max(columns) - min(columns) + 1) * block_size,
            (max(rows) - min(rows) + 1) * block_size)
    x, y = center_in_rect(size, area)
    return (x - min(columns) * block_size, y - min(rows) * block_size)


def pause_position(size: tuple, field: tuple) -> tuple:
    """Позиция надписи паузы по центру поля, не левее края окна."""
    x, y = center_in_rect(size, field)
    return (max(x, 0), y)


def settings_field_positions(slot: int, top: int) -> tuple:
    """Позиции названия и значения в строке slot таблицы настроек."""
    return (slot_position(slot, (SETTINGS_NAME_X, top), SETTINGS_SLOT_STEP),
            slot_position(slot, (SETTINGS_VALUE_X, top), SETTINGS_SLOT_STEP))


def settings_hint_key(selected: int, fields: list) -> str:
    """Ключ подсказки для выбранной строки; за последним полем идёт кнопка."""
    if selected >= len(fields):
        return "hint_start"
    if fields[selected][0] == "language":
        return "hint_change"
    step = fields[selected][1]
    return "hint_toggle" if step is None else "hint_change"


def game_over_finished(elapsed_ms: int, key_pressed: bool) -> bool:
    """True, когда пора убрать надпись конца игры."""
    if elapsed_ms >= GAME_OVER_TIMEOUT_MS:
        return True
    return key_pressed and elapsed_ms >= GAME_OVER_KEY_GUARD_MS


class SlotCursor:
    """Указатель мест. Сбрасывается в начале каждого кадра."""

    def __init__(self, count: int = PANEL_SLOTS, reserved: tuple = (NEXT_SHAPE_SLOT,)):
        self.count = count
        self.reserved = reserved
        self.pointer = 1

    def reset(self) -> None:
        self.pointer = 1

    def take(self, slot=None) -> int:
        """Занимает место и возвращает его номер."""
        slot, self.pointer = resolve_slot(self.pointer, slot, self.count, self.reserved)
        return slot


PANEL_CURSOR = SlotCursor()


def draw_slot_text(surface, text, font, cursor, origin, step,
                   slot=None, color=PANEL_LABEL_COLOR):
    """Рисует надпись на своём месте. Возвращает (x, y) под надписью."""
    x, y = slot_position(cursor.take(slot), origin, step)
    label = font.render(text, 1, color)
    surface.blit(label, (x, y))
    return (x, y + label.get_height())


def draw_text_middle(surface, text, size, color, text_y=None, config=None):
    if config is None:
        font = pygame.font.SysFont('comicsans', size, bold=True)
    else:
        font = fit_font(text, size, overlay_width(config), bold=True)
    label = font.render(text, 1, color)
    if config is not None:
        sw = config["s_width"]
        sh = config["s_height"]
    else:
        sw, sh = s_width, s_height
    text_y = sh/2 - label.get_height()/2 if not text_y else text_y
    if config is None:
        text_x = sw/2 - label.get_width()/2
    else:
        field = (config["top_left_x"], config["top_left_y"],
                 config["play_width"], config["play_height"])
        text_x = pause_position(label.get_size(), field)[0]
    surface.blit(label, (text_x, text_y))
    return text_y + label.get_height()


def draw_grid(surface, row, col, config=None):
    if config is None:
        sx, sy = top_left_x, top_left_y
        bs, pw, ph = BLOCK_SIZE, play_width, play_height
    else:
        if not config.get("show_grid", True):
            return
        sx = config["top_left_x"]
        sy = config["top_left_y"]
        bs = config["block_size"]
        pw = config["play_width"]
        ph = config["play_height"]
    for i in range(row):
        pygame.draw.line(surface, (128,128,128), (sx, sy + i * bs), (sx + pw, sy + i * bs))  # horizontal lines
        for j in range(col):
            pygame.draw.line(surface, (128,128,128), (sx + j * bs, sy), (sx + j * bs, sy + ph))  # vertical lines


def clear_rows(grid, locked):
    """Возвращает количество очищенных рядов. Аргументы: grid для проверки и словарь locked, который функция изменяет на месте."""
    # Собирает номера строк, в которых нет пустых клеток.
    full_rows = [i for i, row in enumerate(grid) if EMPTY not in row]

    # Если заполненных рядов нет, пустой список считается ложным, и функция сразу возвращает 0.
    if not full_rows:
        return 0

    # Для каждого заполненного ряда проходит по всем столбцам и удаляет клетку (x, y) из locked
    for y in full_rows:
        for x in range(len(grid[y])):
            locked.pop((x, y), None)

    new_locked = {}
    for (x, y), color in locked.items():
        # Считает, сколько очищенных рядов находится ниже текущей клетки
        # (r > y, потому что нижние ряды имеют бо́льшие номера). Именно на столько клетка должна опуститься.
        # Пример: при full_rows = [17, 19] клетка в ряду 15 опускается на 2,
        # клетка в ряду 18 (между очищенными) — на 1, клетка в ряду 10 — тоже на 2.
        shift = sum(1 for r in full_rows if r > y)
        # Записывает клетку на новое место: тот же столбец x, строка y + shift. Цвет сохраняется.
        new_locked[(x, y + shift)] = color

    # Очищает исходный словарь и копирует в него новые позиции.
    locked.clear()
    locked.update(new_locked)
    # Возвращает количество очищенных рядов, которое используется для начисления очков (LINE_SCORES).
    return len(full_rows)


def draw_next_shape(surface, shape, config=None):
    font = pygame.font.SysFont('comicsans', 30, bold=True, italic=True)
    if config is None:
        origin, bs = dashb_xy, BLOCK_SIZE
    else:
        origin, bs = config["dashb_xy"], config["block_size"]
    font = place_font("next_shape", font)
    sx, sy = draw_slot_text(surface, tr("next_shape"), font, PANEL_CURSOR,
                            origin, PANEL_SLOT_STEP, slot=NEXT_SHAPE_SLOT)
    form = shape.shape[shape.rotation % len(shape.shape)]
    area = preview_area(sx, sy, font.size(tr("next_shape"))[0], bs)
    sx, sy = shape_offset(form, bs, area)
    for i, line in enumerate(form):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                pygame.draw.rect(surface, shape.color, (sx + j * bs, sy + i * bs, bs, bs), 0)


def draw_pause_overlay(surface, config=None):
    """Рисует надпись 'Paused' по центру игрового поля."""
    if config is None:
        font = pygame.font.SysFont('comicsans', 60, bold=True)
    else:
        font = fit_font(tr("paused"), 60, overlay_width(config), bold=True)
    label = font.render(tr("paused"), 1, PAUSE_TEXT_COLOR)
    if config is None:
        field = (top_left_x, top_left_y, play_width, play_height)
    else:
        field = (config["top_left_x"], config["top_left_y"],
                 config["play_width"], config["play_height"])
    surface.blit(label, pause_position(label.get_size(), field))

def draw_title(surface, xy, center_x=None):
    # TetriX Title
    font = pygame.font.SysFont('comicsans', 60, bold=True, italic=True)
    label = font.render(PROGRAM_NAME, 1, (255, 255, 255))
    if center_x is not None:
        xy = (center_x - label.get_width() // 2, xy[1])
    surface.blit(label, xy)
    return (label.get_width(), label.get_height())

def draw_checkbox(surface, xy, checked, color):
    """Рисует квадрат, при checked с галочкой."""
    x, y = xy
    size = CHECKBOX_SIZE
    pygame.draw.rect(surface, color, (x, y, size, size), 2)
    if checked:
        points = [(x + 4, y + size // 2), (x + size // 2 - 1, y + size - 5),
                  (x + size - 4, y + 4)]
        pygame.draw.lines(surface, color, False, points, 3)


def draw_settings_screen(surface, config, selected_index, screen_w, screen_h):
    """Рисует экран настроек. Все тексты через tr()."""
    # Заголовок
    font = pygame.font.SysFont('comicsans', 40, bold=True)
    label = place_font("settings", font).render(tr("settings"), 1, (255, 255, 255))
    center_x = SETTINGS_WIN_W // 2
    x = center_x - label.get_width() // 2
    y = 10
    (w, h) = draw_title(surface, (x, y), center_x)
    y = h + 20
    surface.blit(label, (x, y))
    y += label.get_height() + 20

    # Поля: таблица из названий и значений
    font_sm = pygame.font.SysFont('comicsans', 24)
    names = SlotCursor(count=len(SETTINGS_FIELDS), reserved=())
    values = SlotCursor(count=len(SETTINGS_FIELDS), reserved=())
    selected_rect = None
    for i, field in enumerate(SETTINGS_FIELDS):
        key, step = field[0], field[1]
        name_xy, value_xy = settings_field_positions(i + 1, y)
        row = pygame.Rect(name_xy[0] - 10, name_xy[1], 300, font_sm.get_height())
        if i == selected_index:
            # Подсветка выбранной строки
            selected_rect = row
            pygame.draw.rect(surface, (100, 255, 100), row.inflate(0, 8), 3)
        draw_slot_text(surface, tr(key), place_font(key, font_sm), names,
                       (SETTINGS_NAME_X, y), SETTINGS_SLOT_STEP, color=(200, 200, 200))
        if key == "language":
            name = LANGUAGES.get(config.get(key), LANGUAGES[DEFAULT_LANGUAGE])
            draw_slot_text(surface, name, fit_font(name, 24, LANGUAGE_VALUE_WIDTH),
                           values, (SETTINGS_VALUE_X, y), SETTINGS_SLOT_STEP,
                           color=(255, 255, 0))
        elif step is None:
            box_y = row.centery - CHECKBOX_SIZE // 2
            draw_checkbox(surface, (value_xy[0], box_y), config.get(key), (255, 255, 0))
            values.take()
        else:
            draw_slot_text(surface, str(config.get(key, "")), font_sm, values,
                           (SETTINGS_VALUE_X, y), SETTINGS_SLOT_STEP,
                           color=(255, 255, 0))

    y += len(SETTINGS_FIELDS) * SETTINGS_SLOT_STEP + 20
    # Кнопка Start Game: рамка только когда выбрана
    global START_BUTTON_RECT
    START_BUTTON_RECT = pygame.Rect(SETTINGS_NAME_X - 10, y - 5, 300, 66)
    btn = START_BUTTON_RECT

    if selected_index == len(SETTINGS_FIELDS):
        selected_rect = btn
        pygame.draw.rect(surface, (100, 255, 100), btn, 3)
    btn_font = pygame.font.SysFont('comicsans', 40, bold=True)
    btn_label = place_font("start_game", btn_font).render(tr("start_game"), 1, (255, 255, 255))
    surface.blit(btn_label, btn_label.get_rect(center=btn.center))

    # Подсказка справа от выбранной строки
    hint_font = pygame.font.SysFont('comicsans', 18)
    if selected_rect is not None:
        hint_key = settings_hint_key(selected_index, SETTINGS_FIELDS)
        hint = place_font(hint_key, hint_font).render(tr(hint_key), 1, (150, 150, 150))
        surface.blit(hint, (SETTINGS_HINT_X, selected_rect.centery - hint.get_height() // 2))

    hy = SETTINGS_WIN_H - 50
    # Предупреждение
    if config["s_width"] > screen_w - SCREEN_MARGIN or config["s_height"] > screen_h - SCREEN_MARGIN:
        warn = place_font("warning_screen", hint_font).render(tr("warning_screen"), 1, (255, 255, 0))
        surface.blit(warn, (SETTINGS_WIN_W // 2 - warn.get_width() // 2, hy - 50))


def draw_score(surface, score, level, lines, high_score, to_next, config=None):
    font = pygame.font.SysFont('comicsans', 30, bold=True, italic=True)
    origin = dashb_xy if config is None else config["dashb_xy"]
    labels = {key: place_font(key, font) for key in
              ("high_score", "your_score", "level", "lines", "to_next_level")}
    fonts = {tr(key): labels[key] for key in labels}
    rows = [
        (tr("high_score"), PANEL_LABEL_COLOR),
        (str(max(high_score, score)), PANEL_VALUE_COLOR),
        (tr("your_score"), PANEL_LABEL_COLOR),
        (str(score), PANEL_VALUE_COLOR),
        (tr("level"), PANEL_LABEL_COLOR),
        (str(level), PANEL_VALUE_COLOR),
        (tr("lines"), PANEL_LABEL_COLOR),
        (str(lines), PANEL_VALUE_COLOR),
        (tr("to_next_level"), PANEL_LABEL_COLOR),
        (str(to_next), PANEL_VALUE_COLOR),
    ]
    for text, color in rows:
        draw_slot_text(surface, text, fonts.get(text, font), PANEL_CURSOR, origin,
                       PANEL_SLOT_STEP, color=color)


def draw_window(surface, grid, config=None):
    surface.fill((0,0,0))
    PANEL_CURSOR.reset()  # новый кадр: места снова с первого
    # TetriX Title
    # font = pygame.font.SysFont('comicsans', 60, bold=True, italic=True)
    # label = font.render(PROGRAM_NAME, 1, (255, 255, 255))
    if config is None:
        tlx, tly = top_left_x, top_left_y
        pw, ph = play_width, play_height
        bs = BLOCK_SIZE
    else:
        tlx = config["top_left_x"]
        tly = config["top_left_y"]
        pw = config["play_width"]
        ph = config["play_height"]
        bs = config["block_size"]
    # surface.blit(label, (tlx + pw + tlx, 10))
    draw_title(surface, title_xy if config is None else config["title_xy"])

    for i in range(len(grid)):
        for j in range(len(grid[i])):
            pygame.draw.rect(surface, grid[i][j], (tlx + j * bs, tly + i * bs, bs, bs), 0)

    # draw grid and border
    rows, cols = len(grid), len(grid[0]) if grid else (10, 20)
    draw_grid(surface, rows, cols, config)
    pygame.draw.rect(surface, (255, 0, 0), (tlx, tly, pw, ph), 5)
    # pygame.display.update()


def run_game_session(config: dict) -> bool:
    """Сохраняет конфиг, запускает игру, возвращает bool."""
    save_config(config, CONFIG_PATH)
    pygame.key.set_repeat(0, 0)  # выключить повтор
    main_window = pygame.display.set_mode((config["s_width"], config["s_height"]))
    return main(main_window, config)


def main(main_window: pygame.Surface, config: dict) -> bool:
    """Возвращает True (игра окончена или Esc) или False (окно закрыто)."""
    pygame.key.set_repeat(0, 0)  # выключить повтор клавиш
    # Установить атрибуты класса Piece
    Piece.rows = config["Piece_rows"]
    Piece.columns = config["Piece_columns"]

    change_piece = False
    run = True
    current_piece = get_shape(config)
    next_piece = get_shape(config)
    clock = pygame.time.Clock()
    fall_time = 0
    score = 0
    total_cleared_rows = 0
    paused = False
    locked_positions = {}
    high_score = read_highscore()

    while run:
        grid = create_grid(locked_positions, config)
        fall_time = advance_fall_time(paused, fall_time, clock.get_rawtime())
        clock.tick()

        level = calculate_level(total_cleared_rows, config)

        # PIECE FALLING CODE
        if fall_time/1000 >= calculate_fall_speed(level, config):
            fall_time = 0
            current_piece.y += 1
            if not valid_space(current_piece, grid, config) and current_piece.y > 0:
                current_piece.y -= 1
                change_piece = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_highscore(score)
                save_config(config)
                return False  # окно закрыто

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    save_highscore(score)
                    save_config(config)
                    return True  # выход на экран настроек

                if event.key == pygame.K_p:
                    paused = toggle_paused(paused)
                    continue

                if not paused:
                    if event.key == pygame.K_LEFT:
                        current_piece.x -= 1
                        if not valid_space(current_piece, grid, config):
                            current_piece.x += 1
                    elif event.key == pygame.K_RIGHT:
                        current_piece.x += 1
                        if not valid_space(current_piece, grid, config):
                            current_piece.x -= 1
                    elif event.key == pygame.K_UP:
                        current_piece.rotation = (current_piece.rotation + 1) % len(current_piece.shape)
                        if not valid_space(current_piece, grid, config):
                            current_piece.rotation = (current_piece.rotation - 1) % len(current_piece.shape)
                    if event.key == pygame.K_DOWN:
                        current_piece.y += 1
                        if not valid_space(current_piece, grid, config):
                            current_piece.y -= 1
                    if event.key == pygame.K_SPACE:
                        dropped = 0
                        while valid_space(current_piece, grid, config):
                            current_piece.y += 1
                            dropped += 1
                        current_piece.y -= 1
                        dropped -= 1
                        score += hard_drop_score(dropped, config)
                        change_piece = True

        shape_pos = convert_shape_form(current_piece)

        for i in range(len(shape_pos)):
            x, y = shape_pos[i]
            if y > -1:
                grid[y][x] = current_piece.color

        if change_piece:
            for pos in shape_pos:
                p = (pos[0], pos[1])
                locked_positions[p] = current_piece.color
            current_piece = next_piece
            next_piece = get_shape(config)
            change_piece = False

            cleared = clear_rows(grid, locked_positions)
            total_cleared_rows += cleared
            score += line_clear_score(cleared, config)

        draw_window(main_window, grid, config)
        draw_next_shape(main_window, next_piece, config)
        draw_score(main_window, score, level, total_cleared_rows, high_score,
                   rows_to_next_level(total_cleared_rows, config), config)
        if paused:
            draw_pause_overlay(main_window, config)
        pygame.display.update()

        if check_lost(locked_positions):
            save_highscore(score)
            save_config(config)
            run = False  # игра окончена, дальше надпись Game Over

    score_text_y = draw_text_middle(main_window, tr("game_over"), 60, (255, 255, 255), config=config)
    draw_text_middle(main_window, f"{tr('your_score')}: {score}", 40, (255, 255, 255), score_text_y, config=config)
    pygame.display.update()
    return wait_game_over()


def wait_game_over() -> bool:
    """Ждёт клавишу или таймаут. Возвращает False, если окно закрыли."""
    pygame.event.clear()  # нажатия, сделанные во время игры
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    while True:
        elapsed = pygame.time.get_ticks() - start
        key_pressed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                key_pressed = True
        if game_over_finished(elapsed, key_pressed):
            return True
        clock.tick(30)


def move_selection(index: int, direction: int, count: int) -> int:
    """Циклически перемещает индекс выбора."""
    return (index + direction) % count


def main_menu():
    # 1. Инициализация экрана (один раз)
    pygame.init()
    screen_info = pygame.display.Info()
    screen_w, screen_h = get_screen_size(screen_info)

    # 2. Загрузить конфиг
    config = load_config(CONFIG_PATH)
    load_translations()
    set_language(config["language"])
    config = recalculate_derived(config)
    # 3. Clamp к экрану
    config = clamp_config_to_screen(config, screen_w, screen_h)
    config = recalculate_derived(config)
    # 4. Создать окно настроек
    main_window = pygame.display.set_mode((SETTINGS_WIN_W, SETTINGS_WIN_H))
    pygame.display.set_caption(f"{PROGRAM_NAME} {VERSION}")
    # 5. Повтор клавиш
    pygame.key.set_repeat(300, 50)
    # 6. Инициализировать кнопку Start Game
    global START_BUTTON_RECT
    START_BUTTON_RECT = pygame.Rect(10, SETTINGS_WIN_H - 150, 300, 66)

    selected = 0  # 0..3 = поля, 4 = кнопка Start Game
    count = len(SETTINGS_FIELDS) + 1  # 5
    run = True

    def launch():
        nonlocal main_window
        if not run_game_session(config):
            return False  # окно игры закрыли
        main_window = pygame.display.set_mode((SETTINGS_WIN_W, SETTINGS_WIN_H))
        pygame.key.set_repeat(300, 50)  # run_game_session его отключил
        pygame.event.clear()
        return True

    while run:
        main_window.fill((0, 0, 0))
        draw_settings_screen(main_window, config, selected, screen_w, screen_h)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False
                elif event.key == pygame.K_UP:
                    selected = move_selection(selected, -1, count)
                elif event.key == pygame.K_DOWN:
                    selected = move_selection(selected, 1, count)
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    if selected < len(SETTINGS_FIELDS):
                        key = SETTINGS_FIELDS[selected][0]
                        direction = 1 if event.key == pygame.K_RIGHT else -1
                        config = change_setting(config, key, direction)
                        config = recalculate_derived(config)
                        config = clamp_config_to_screen(config, screen_w, screen_h)
                        config = recalculate_derived(config)
                elif event.key == pygame.K_SPACE:
                    if selected < len(SETTINGS_FIELDS):
                        key = SETTINGS_FIELDS[selected][0]
                        if key == "show_grid":
                            config = toggle_setting(config, key)
                    else:
                        run = launch()
                        break
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    run = launch()
                    break
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if START_BUTTON_RECT.collidepoint(event.pos):
                    run = launch()
                    break
    save_config(config, CONFIG_PATH)  # все пути выхода из меню
    pygame.quit()


if __name__ == '__main__':
    main_menu()