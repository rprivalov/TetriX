#!/usr/bin/env python3
import json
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

# GLOBALS CONSTANT and VARS
PROGRAM_NAME = "TetriX"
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


def line_clear_score(cleared):
    return LINE_SCORES.get(cleared, 0)


def hard_drop_score(cells):
    return max(cells, 0) * HARD_DROP_POINTS


def calculate_level(total_cleared_rows):
    """Возвращает текущий уровень (от 1). +1 за каждые ROWS_PER_LEVEL рядов."""
    return 1 + total_cleared_rows // ROWS_PER_LEVEL


def calculate_fall_speed(level):
    """Возвращает скорость падения для уровня. Минимум MIN_FALL_SPEED."""
    speed = FALL_SPEED - (level - 1) * LEVEL_SPEED_STEP
    return max(speed, MIN_FALL_SPEED)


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

def create_grid(locked_positions=None):
    locked_positions = locked_positions or {}
    cols, rows = BOARD_SIZE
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


def valid_space(shape, grid):
    cols, rows = BOARD_SIZE
    accepted = {(j, i) for i in range(rows) for j in range(cols) if grid[i][j] == EMPTY}
    return all(pos in accepted or pos[1] < 0 for pos in convert_shape_form(shape))


def check_lost(positions):
    for pos in positions:
        _x, y = pos
        if y < 1:
            return True
    return False


def get_shape():
    return Piece(5, 0, random.choice(shapes))


def draw_text_middle(text, size, color, surface, text_y = None):
    font = pygame.font.SysFont('comicsans', size, bold=True)
    label = font.render(text, 1, color)
    text_y = s_height/2 - label.get_height()/2 if not text_y else text_y
    surface.blit(label, (s_width/2 - label.get_width()/2, text_y))
    return text_y + label.get_height()


def draw_grid(surface, row, col):
    sx = top_left_x
    sy = top_left_y
    for i in range(row):
        pygame.draw.line(surface, (128,128,128), (sx, sy + i * BLOCK_SIZE), (sx + play_width, sy + i * BLOCK_SIZE))  # horizontal lines
        for j in range(col):
            pygame.draw.line(surface, (128,128,128), (sx + j * BLOCK_SIZE, sy), (sx + j * BLOCK_SIZE, sy + play_height))  # vertical lines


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


def draw_next_shape(shape, surface):
    font = pygame.font.SysFont('comicsans', 30, bold=True, italic=True)
    label = font.render('Next Shape', 1, (255,255,255))

    sx = dashb_xy[0]
    sy = dashb_xy[1] + label.get_height() * 8
#    sx = top_left_x + play_width + 50
#    sy = top_left_y + play_height - BLOCK_SIZE * shape_size
    surface.blit(label, (sx, sy))
    form = shape.shape[shape.rotation % len(shape.shape)]
    sy += label.get_height()
    for i, line in enumerate(form):
        row = list(line)
        for j, column in enumerate(row):
            if column == '0':
                pygame.draw.rect(surface, shape.color, (sx + j * BLOCK_SIZE, sy + i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 0)


def draw_pause_overlay(surface):
    """Рисует надпись 'Paused' по центру экрана."""
    draw_text_middle("Paused", 60, PAUSE_TEXT_COLOR, surface)

def draw_score(score, level, lines, high_score, surface):
    font = pygame.font.SysFont('comicsans', 30, bold=True, italic=True)
    score_label = font.render('Yours Score', 1, (255, 255, 255))
    score_value = font.render(str(score), 1, (255, 255, 0))
    level_label = font.render('Current Level', 1, (255, 255, 255))
    level_value = font.render(str(level), 1, (255, 255, 0))
    lines_label = font.render('Lines cleared', 1, (255, 255, 255))
    lines_value = font.render(str(lines), 1, (255, 255, 0))
    hs_label = font.render('High Score', 1, (255, 255, 255))
    hs_value = font.render(str(max(high_score, score)), 1, (255, 255, 0))

    #sx = top_left_x + play_width + 50
    sx = dashb_xy[0]
    sy = dashb_xy[1]

    surface.blit(hs_label, (sx, sy))
    surface.blit(hs_value, (sx, sy + hs_label.get_height()))
    surface.blit(score_label, (sx, sy + hs_label.get_height() + hs_value.get_height()))
    surface.blit(score_value, (sx, sy + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(level_label, (sx, sy + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(level_value, (sx, sy + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(lines_label, (sx, sy + level_value.get_height() + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))
    surface.blit(lines_value, (sx, sy + lines_label.get_height() + level_value.get_height() + level_label.get_height() + score_value.get_height() + score_label.get_height() + hs_value.get_height() + hs_label.get_height()))

def draw_window(surface, grid):
    surface.fill((0,0,0))
    # TetriX Title
    font = pygame.font.SysFont('comicsans', 60, bold=True, italic=True)
    label = font.render(PROGRAM_NAME, 1, (255, 255, 255))

    #surface.blit(label, ((s_width - top_left_x + play_width) / 2 - (label.get_width() / 2), 10))
    surface.blit(label, title_xy)

    for i in range(len(grid)):
        for j in range(len(grid[i])):
            pygame.draw.rect(surface, grid[i][j], (top_left_x + j * BLOCK_SIZE, top_left_y + i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 0)

    # draw grid and border
    draw_grid(surface, 20, 10)
    pygame.draw.rect(surface, (255, 0, 0), (top_left_x, top_left_y, play_width, play_height), 5)
    # pygame.display.update()


def main():
    change_piece = False
    run = True
    current_piece = get_shape()
    next_piece = get_shape()
    clock = pygame.time.Clock()
    fall_time = 0
    score = 0
    total_cleared_rows = 0
    paused = False
    locked_positions = {}  # (x,y):(255,0,0)
    high_score = read_highscore()

    while run:
        grid = create_grid(locked_positions)
        fall_time = advance_fall_time(paused, fall_time, clock.get_rawtime())
        clock.tick()

        level = calculate_level(total_cleared_rows)

        # PIECE FALLING CODE
        if fall_time/1000 >= calculate_fall_speed(level):
            fall_time = 0
            current_piece.y += 1
            if not (valid_space(current_piece, grid)) and current_piece.y > 0:
                current_piece.y -= 1
                change_piece = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_highscore(score)
                run = False
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = toggle_paused(paused)
                    continue

                if not paused:
                    if event.key == pygame.K_LEFT:
                        current_piece.x -= 1
                        if not valid_space(current_piece, grid):
                            current_piece.x += 1
                    elif event.key == pygame.K_RIGHT:
                        current_piece.x += 1
                        if not valid_space(current_piece, grid):
                            current_piece.x -= 1
                    elif event.key == pygame.K_UP:
                        # rotate shape
                        current_piece.rotation = (current_piece.rotation + 1) % len(current_piece.shape)
                        if not valid_space(current_piece, grid):
                            current_piece.rotation = (current_piece.rotation - 1) % len(current_piece.shape)
                    if event.key == pygame.K_DOWN:
                        # move shape down
                        current_piece.y += 1
                        if not valid_space(current_piece, grid):
                            current_piece.y -= 1
                    if event.key == pygame.K_SPACE:
                        # hard drop: опустить до упора и зафиксировать сразу
                        dropped = 0
                        while valid_space(current_piece, grid):
                            current_piece.y += 1
                            dropped += 1
                        current_piece.y -= 1
                        dropped -= 1
                        score += hard_drop_score(dropped)
                        change_piece = True

        shape_pos = convert_shape_form(current_piece)

        # add piece to the grid for drawing
        for i in range(len(shape_pos)):
            x, y = shape_pos[i]
            if y > -1:
                grid[y][x] = current_piece.color

        # IF PIECE HIT GROUND
        if change_piece:
            for pos in shape_pos:
                p = (pos[0], pos[1])
                locked_positions[p] = current_piece.color
            current_piece = next_piece
            next_piece = get_shape()
            change_piece = False

            # проверяем заполненные ряды и начисляем очки
            cleared = clear_rows(grid, locked_positions)
            total_cleared_rows += cleared
            score += line_clear_score(cleared)

        draw_window(win, grid)
        draw_next_shape(next_piece, win)
        draw_score(score, level, total_cleared_rows, high_score, win)
        if paused:
            draw_pause_overlay(win)
        pygame.display.update()

        # Check if user lost
        if check_lost(locked_positions):
            save_highscore(score)
            run = False

    score_text_y = draw_text_middle("Game Over!", 60, (255, 255, 255), win)
    draw_text_middle(f"Yours Score: {score}", 40, (255, 255, 255), win, score_text_y)
    pygame.display.update()
    pygame.time.delay(2000)

def main_menu():
    run = True
    while run:
        win.fill((0,0,0))
        draw_text_middle('Press any key to begin.', 50, (255, 255, 255), win)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                main()
    pygame.quit()

# Main game loop. Start game
if __name__ == '__main__':
    win = pygame.display.set_mode((s_width, s_height))
    pygame.display.set_caption(PROGRAM_NAME)
    main_menu()