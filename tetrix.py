#!/usr/bin/env python3
import copy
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
START_BUTTON_RECT = None  # инициализируется после pygame.init()

# GLOBALS CONSTANT and VARS
PROGRAM_NAME = "TetriX"
VERSION = "1.0"  # <major>.<minor>, совпадает с тегом v<VERSION>
BLOCK_SIZE = 30
BOARD_SIZE = (10, 20)
EMPTY = (0, 0, 0)
PAUSE_TEXT_COLOR = (255, 255, 255)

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
        "start_game": "Start Game",
        "hint_select": "Up/Down Select",
        "hint_change": "Left/Right Change",
        "hint_toggle": "Space Toggle",
        "hint_start": "Enter Start",
        "hint_quit": "Esc Quit",
        "warning_screen": "Warning: window may not fit on screen",
    },
}


def tr(key: str) -> str:
    """Возвращает строку по ключу. Для неизвестного ключа — key."""
    return STRINGS["en"].get(key, key)


# SETTINGS_FIELDS
SETTINGS_FIELDS = [
    ("block_size", 5, 15, 60),       # (key, step, min, max)
    ("board_width", 1, 5, 30),
    ("board_height", 1, 10, 40),
    ("show_grid", None, None, None), # чекбокс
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
    result["s_width"] = result["play_width"] + 400
    result["s_height"] = result["play_height"] + 50
    result["top_left_x"] = 50
    result["top_left_y"] = (result["s_height"] - result["play_height"]) // 2
    result["title_xy"] = (result["top_left_x"] + result["play_width"] + result["top_left_x"], 10)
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


def draw_text_middle(surface, text, size, color, text_y=None, config=None):
    font = pygame.font.SysFont('comicsans', size, bold=True)
    label = font.render(text, 1, color)
    if config is not None:
        sw = config["s_width"]
        sh = config["s_height"]
    else:
        sw, sh = s_width, s_height
    text_y = sh/2 - label.get_height()/2 if not text_y else text_y
    surface.blit(label, (sw/2 - label.get_width()/2, text_y))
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
    label = font.render('Next Shape', 1, (255,255,255))
    if config is None:
        sx = dashb_xy[0]
        sy = dashb_xy[1] + label.get_height() * 8
        bs = BLOCK_SIZE
    else:
        sx = config["dashb_xy"][0]
        sy = config["dashb_xy"][1] + label.get_height() * 8
        bs = config["block_size"]
    surface.blit(label, (sx, sy))
    form = shape.shape[shape.rotation % len(shape.shape)]
    sy += label.get_height()
    for i, line in enumerate(form):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                pygame.draw.rect(surface, shape.color, (sx + j * bs, sy + i * bs, bs, bs), 0)


def draw_pause_overlay(surface):
    """Рисует надпись 'Paused' по центру экрана."""
    draw_text_middle(surface, "Paused", 60, PAUSE_TEXT_COLOR)

def draw_title(surface, xy):
    # TetriX Title
    font = pygame.font.SysFont('comicsans', 60, bold=True, italic=True)
    label = font.render(PROGRAM_NAME, 1, (255, 255, 255))
    surface.blit(label, xy)
    return (label.get_width(), label.get_height())

def draw_settings_screen(surface, config, selected_index, screen_w, screen_h):
    """Рисует экран настроек. Все тексты через tr()."""
    # Заголовок
    font = pygame.font.SysFont('comicsans', 40, bold=True)
    label = font.render(tr("settings"), 1, (255, 255, 255))
    x = SETTINGS_WIN_W // 2 - label.get_width() // 2
    y = 10
    (w, h) = draw_title(surface, (x, y))
    y = h + 20
    surface.blit(label, (x, y))
    y += label.get_height() + 20

    # Поля
    font_sm = pygame.font.SysFont('comicsans', 24)
    for i, field in enumerate(SETTINGS_FIELDS):
        key, step, min_val, max_val = field
        label = font_sm.render(tr(key), 1, (200, 200, 200))
        value_str = str(config.get(key, ""))
        value_label = font_sm.render(value_str, 1, (255, 255, 0))
        if i == selected_index:
            # Подсветка выбранного поля
            pygame.draw.rect(surface, (100, 255, 100), (x - 10, y - 5, 300, label.get_height() + value_label.get_height()), 3)
        surface.blit(label, (x, y))
        surface.blit(value_label, (x, y + 25))
        y += 55

    y += 20
    # Кнопка Start Game: рамка только когда выбрана
    global START_BUTTON_RECT
    START_BUTTON_RECT = pygame.Rect(x - 10, y - 5, 300, 66)
    btn = START_BUTTON_RECT

    if selected_index == len(SETTINGS_FIELDS):
        pygame.draw.rect(surface, (100, 255, 100), btn, 3)
    btn_font = pygame.font.SysFont('comicsans', 40, bold=True)
    btn_label = btn_font.render(tr("start_game"), 1, (255, 255, 255))
    surface.blit(btn_label, (btn.x + 10, btn.y + (btn.height - btn_label.get_height()) // 2))

    # Подсказки
    hints = [
        tr("hint_select"),
        tr("hint_change"),
        tr("hint_toggle"),
        tr("hint_start"),
        tr("hint_quit"),
    ]
    hint_font = pygame.font.SysFont('comicsans', 18)
    hy = SETTINGS_WIN_H - 50
    hx = 20
    for h in hints:
        h_label = hint_font.render(h, 1, (150, 150, 150))
        surface.blit(h_label, (hx, hy))
        hx += h_label.get_width() + 20

    # Предупреждение
    if config["s_width"] > screen_w - SCREEN_MARGIN or config["s_height"] > screen_h - SCREEN_MARGIN:
        warn = hint_font.render(tr("warning_screen"), 1, (255, 255, 0))
        surface.blit(warn, (SETTINGS_WIN_W // 2 - warn.get_width() // 2, hy - 50))


def draw_score(surface, score, level, lines, high_score, config=None):
    font = pygame.font.SysFont('comicsans', 30, bold=True, italic=True)
    score_label = font.render('Yours Score', 1, (255, 255, 255))
    score_value = font.render(str(score), 1, (255, 255, 0))
    level_label = font.render('Current Level', 1, (255, 255, 255))
    level_value = font.render(str(level), 1, (255, 255, 0))
    lines_label = font.render('Lines cleared', 1, (255, 255, 255))
    lines_value = font.render(str(lines), 1, (255, 255, 0))
    hs_label = font.render('High Score', 1, (255, 255, 255))
    hs_value = font.render(str(max(high_score, score)), 1, (255, 255, 0))
    if config is None:
        sx = dashb_xy[0]
        sy = dashb_xy[1]
    else:
        sx = config["dashb_xy"][0]
        sy = config["dashb_xy"][1]
    surface.blit(hs_label, (sx, sy))
    surface.blit(hs_value, (sx, sy + hs_label.get_height()))
    surface.blit(score_label, (sx, sy + hs_label.get_height() + hs_value.get_height()))
    surface.blit(score_value, (sx, sy + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(level_label, (sx, sy + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(level_value, (sx, sy + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(lines_label, (sx, sy + level_value.get_height() + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(lines_value, (sx, sy + lines_label.get_height() + level_value.get_height() + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))


def draw_window(surface, grid, config=None):
    surface.fill((0,0,0))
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
    draw_title(surface, (tlx + pw + tlx, 10))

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
    """Возвращает True (игра окончена) или False (окно закрыто)."""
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
        draw_score(main_window, score, level, total_cleared_rows, high_score, config)
        if paused:
            draw_pause_overlay(main_window)
        pygame.display.update()

        if check_lost(locked_positions):
            save_highscore(score)
            save_config(config)
            return True  # игра окончена

    score_text_y = draw_text_middle(main_window, "Game Over!", 60, (255, 255, 255), config=config)
    draw_text_middle(main_window, f"Yours Score: {score}", 40, (255, 255, 255), score_text_y, config=config)
    pygame.display.update()
    pygame.time.delay(2000)
    return True


def move_selection(index: int, direction: int, count: int) -> int:
    """Циклически перемещает индекс выбора."""
    return (index + direction) % count


def main_menu():
    # 1. Инициализация экрана (один раз)
    pygame.init()
    screen_info = pygame.display.Info()
    screen_w, screen_h = get_screen_size(screen_info)

    # 2. Загрузить конфиг
    config = load_config()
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
                        config = adjust_setting(config, key, direction)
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
    pygame.quit()


if __name__ == '__main__':
    main_menu()