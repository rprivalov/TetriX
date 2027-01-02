"""Тест конца игры: после проигрыша выводится надпись Game Over (issue #19)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.app import App
from controller.game_over_controller import GameOverController
from model.board import Board
from view.game_view import GameView


def test_game_over_texts_are_shown(monkeypatch, tmp_path):
    shown = []
    monkeypatch.setattr(Board, "lost", property(lambda board: True))
    monkeypatch.setattr(GameView, "_draw_middle",
                        lambda view, surface, text, *args: shown.append(text))
    monkeypatch.setattr(GameOverController, "wait", lambda controller: True)
    pygame.init()
    app = App(tmp_path, "test")
    app.prepare()
    assert app.play() is True
    assert shown == ["Game Over!", "Your Score: 0"]
    pygame.quit()


@pytest.mark.parametrize("elapsed, key_pressed, finished", [
    (0, False, False),
    (100, True, False),     # случайное нажатие сразу после проигрыша
    (500, True, True),
    (29999, False, False),
    (30000, False, True),
])
def test_game_over_finished(elapsed, key_pressed, finished):
    assert GameOverController().finished(elapsed, key_pressed) is finished


def _fake_wait(monkeypatch, ticks, events):
    ticks, events = iter(ticks), iter(events)
    monkeypatch.setattr(pygame.time, "get_ticks", lambda: next(ticks))
    monkeypatch.setattr(pygame.event, "get", lambda: next(events))
    monkeypatch.setattr(pygame.event, "clear", lambda: None)


def test_wait_ends_on_key(monkeypatch):
    key = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)
    _fake_wait(monkeypatch, [0, 1000], [[key]])
    assert GameOverController().wait() is True


def test_wait_ends_on_timeout(monkeypatch):
    _fake_wait(monkeypatch, [0, 1000, 30000], [[], []])
    assert GameOverController().wait() is True


def test_wait_window_closed(monkeypatch):
    _fake_wait(monkeypatch, [0, 100], [[pygame.event.Event(pygame.QUIT)]])
    assert GameOverController().wait() is False
