"""Тесты выхода из игры по Esc (issue #28)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.app import App
from controller.game_over_controller import GameOverController
from view.game_view import GameView


def _key(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def _run_game(monkeypatch, tmp_path, frames):
    """Проводит партию с заданными событиями по кадрам."""
    calls = {"highscore": [], "config": 0, "texts": [], "wait": 0}

    def save_config(settings):
        calls["config"] += 1

    def wait(controller):
        calls["wait"] += 1
        return True

    events = iter(frames)
    monkeypatch.setattr(GameView, "draw_game_over",
                        lambda view, surface, score: calls["texts"].append(score))
    monkeypatch.setattr(GameOverController, "wait", wait)
    # если Esc не сработает, кадры кончатся и придёт закрытие окна
    monkeypatch.setattr(pygame.event, "get",
                        lambda: next(events, [pygame.event.Event(pygame.QUIT)]))
    pygame.init()
    app = App(tmp_path, "test")
    app.prepare()
    monkeypatch.setattr(app.highscores, "save", calls["highscore"].append)
    monkeypatch.setattr(app.store, "save", save_config)
    result = app.play()
    pygame.quit()
    return result, calls


@pytest.mark.parametrize("frames", [
    [[_key(pygame.K_ESCAPE)]],
    [[_key(pygame.K_p)], [_key(pygame.K_ESCAPE)]],
], ids=["игра", "пауза"])
def test_escape_returns_to_menu(monkeypatch, tmp_path, frames):
    result, calls = _run_game(monkeypatch, tmp_path, frames)
    assert result is True
    assert calls["highscore"] == [0]
    assert calls["config"] == 1
    assert calls["texts"] == []
    assert calls["wait"] == 0


def test_window_close_still_returns_false(monkeypatch, tmp_path):
    result, _calls = _run_game(monkeypatch, tmp_path, [])
    assert result is False
