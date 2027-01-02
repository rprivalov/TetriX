"""Поведение игрового кадра, которое сохраняет рефакторинг (issue #33)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller import app as app_module
from controller.app import App
from controller.game_over_controller import GameOverController
from model.game import Game
from model.piece import Piece
from model.settings import Settings
from view.game_view import GameView

SPACE, ESC, P = pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_p
LEFT, DOWN, UP = pygame.K_LEFT, pygame.K_DOWN, pygame.K_UP
FILL = (9, 9, 9)


def row(y, skip=()):
    """Ряд поля 10x20 без столбцов skip."""
    return {(x, y): FILL for x in range(10) if x not in skip}


class GameRun:
    """Проводит партию по заданным кадрам и записывает каждый кадр.

    frames: клавиши по кадрам, затем окно закрывается. raw: время кадров, мс.
    """

    def __init__(self, monkeypatch, tmp_path, shape, frames, raw=(), locked=None, **settings):
        self.frames, self.saved = [], []
        self._events, self._raw = iter(frames), iter(raw)
        self._preset = dict(locked or {})
        self._shape = shape
        self._patch(monkeypatch)
        pygame.init()
        app = App(tmp_path, "test")
        app.prepare()
        app.settings = Settings(**settings)
        app.store = app.highscores = self
        self.result = app.play()
        pygame.quit()

    def _patch(self, monkeypatch):
        monkeypatch.setattr(app_module, "Game", self._new_game)
        monkeypatch.setattr(GameView, "draw", self._record)
        monkeypatch.setattr(GameOverController, "wait", lambda self: True)
        monkeypatch.setattr(pygame.event, "get", self._next_events)
        monkeypatch.setattr(pygame.time, "Clock", lambda: self)

    # файлы настроек и рекорда
    def load(self):
        return 0

    def save(self, value):
        self.saved.append("config" if isinstance(value, Settings) else value)

    # часы
    def get_rawtime(self):
        return next(self._raw, 0)

    def tick(self, *args):
        return 0

    def _new_game(self, settings, rng):
        self.game = Game(settings, self)
        self.game.board.locked.update(self._preset)
        self.piece = self.game.current
        return self.game

    # случайный выбор фигуры
    def choice(self, shapes):
        return self._shape

    @property
    def locked(self):
        return self.game.board.locked

    @property
    def lost(self):
        return self.game.over

    def _next_events(self):
        keys = next(self._events, None)
        if keys is None:
            return [pygame.event.Event(pygame.QUIT)]
        return [pygame.event.Event(pygame.KEYDOWN, key=key) for key in keys]

    def _record(self, surface, game, high_score):
        piece, grid = self.piece, game.frame_grid
        self.frames.append({
            "x": piece.x, "y": piece.y, "rotation": piece.rotation,
            "full": sum((0, 0, 0) not in line for line in grid),
            "filled": sum(cell != (0, 0, 0) for line in grid for cell in line),
            "score": game.score, "level": game.frame_level,
            "lines": game.lines, "to_next": game.rows_to_next_level,
        })

    def column(self, name):
        return [frame[name] for frame in self.frames]


@pytest.fixture
def play(monkeypatch, tmp_path):
    return lambda *args, **kwargs: GameRun(monkeypatch, tmp_path, *args, **kwargs)


# Фиксация фигуры после всех событий кадра

def test_hard_drop_locks_in_same_frame(play):
    run = play(Piece.O, [[SPACE]])
    assert run.frames[0]["score"] == 40
    assert set(run.locked) == {(4, 18), (5, 18), (4, 19), (5, 19)}


def test_move_after_hard_drop_in_same_frame(play):
    run = play(Piece.O, [[SPACE, LEFT]])
    assert run.frames[0]["score"] == 40
    assert set(run.locked) == {(3, 18), (4, 18), (3, 19), (4, 19)}


def test_two_hard_drops_in_same_frame(play):
    run = play(Piece.O, [[SPACE, SPACE]])
    assert run.frames[0]["score"] == 40
    assert len(run.locked) == 4


def test_escape_after_hard_drop_keeps_score(play):
    run = play(Piece.O, [[SPACE, ESC]])
    assert run.result is True
    assert run.saved == [40, "config"]
    assert run.frames == []


# Время падения

def test_fall_needs_full_interval(play):
    assert play(Piece.O, [[], []], [449, 1]).column("y") == [0, 1]


def test_one_step_per_frame_and_remainder_is_dropped(play):
    assert play(Piece.O, [[], []], [5000, 0]).column("y") == [1, 1]


def test_pause_resets_fall_time(play):
    run = play(Piece.O, [[], [P], [P], [], []], [449, 0, 0, 449, 1])
    assert run.column("y") == [0, 0, 0, 0, 1]


def test_piece_falls_in_frame_of_pause_key(play):
    run = play(Piece.O, [[P], [], []], [450, 1000, 1000])
    assert run.column("y") == [1, 1, 1]


def test_keys_are_ignored_on_pause(play):
    frame = play(Piece.O, [[P, SPACE, LEFT]]).frames[0]
    assert (frame["x"], frame["y"], frame["score"]) == (5, 0, 0)


# Движение

def test_soft_drop_has_no_score_and_does_not_lock(play):
    run = play(Piece.O, [[DOWN] * 25])
    assert (run.frames[0]["y"], run.frames[0]["score"]) == (20, 0)
    assert run.locked == {}


def test_move_after_landing_in_same_frame(play):
    run = play(Piece.O, [[DOWN] * 25, [LEFT]], [0, 450])
    assert set(run.locked) == {(3, 18), (4, 18), (3, 19), (4, 19)}


def test_piece_above_field_can_leave_side(play):
    run = play(Piece.I, [[LEFT] * 9, []], [0, 450])
    assert run.lost is True
    assert run.saved == [0, "config"]
    assert set(run.locked) == {(-4, -4), (-4, -3), (-4, -2), (-4, -1)}


def test_blocked_rotation_is_cancelled(play):
    frame = play(Piece.I, [[DOWN] * 6 + [LEFT] * 9 + [UP]]).frames[0]
    assert (frame["x"], frame["rotation"]) == (0, 0)


# Очистка рядов и конец игры

def test_clear_two_rows(play):
    locked = {**row(18, (4, 5)), **row(19, (4, 5))}
    run = play(Piece.O, [[SPACE], []], locked=locked)
    first, second = run.frames
    assert (first["score"], first["lines"], first["to_next"]) == (340, 2, 3)
    assert first["full"] == 2      # заполненные ряды видны ещё один кадр
    assert second["filled"] == 0


def test_level_is_shown_one_frame_later(play):
    locked = {}
    for y in range(16, 20):
        locked.update(row(y, (5,)))
    # фигура I стоит в столбце x - 2 + 2 = 5
    run = play(Piece.I, [[DOWN] * 4 + [SPACE], []], locked=locked, rows_per_level=4)
    assert run.column("score") == [832, 832]
    assert run.column("level") == [1, 2]
    assert run.column("to_next") == [4, 4]


def test_game_is_lost_at_top_row(play):
    run = play(Piece.O, [[SPACE]], locked={(4, y): FILL for y in range(1, 20)})
    assert run.lost is True
    assert run.result is True
    assert run.saved == [2, "config"]


def test_cleared_row_saves_game(play):
    locked = {**row(1, (4, 5)), **{(4, y): FILL for y in range(2, 20)}}
    run = play(Piece.O, [[SPACE], []], locked=locked)
    assert run.lost is False
    assert (run.frames[0]["score"], run.frames[0]["lines"]) == (104, 1)
    assert len(run.frames) == 2
