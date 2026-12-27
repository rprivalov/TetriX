"""Тесты выхода из игры по Esc (issue #28)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

import tetrix


def _key(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def _run_game(monkeypatch, frames):
    """Запускает main с заданными событиями по кадрам."""
    calls = {"highscore": [], "config": 0, "texts": [], "wait": 0}

    def save_config(*args, **kwargs):
        calls["config"] += 1

    def wait_game_over():
        calls["wait"] += 1
        return True

    events = iter(frames)
    monkeypatch.setattr(tetrix, "read_highscore", lambda *a, **k: 0)
    monkeypatch.setattr(tetrix, "save_highscore",
                        lambda score, *a, **k: calls["highscore"].append(score))
    monkeypatch.setattr(tetrix, "save_config", save_config)
    monkeypatch.setattr(tetrix, "draw_text_middle",
                        lambda surface, text, *a, **k: calls["texts"].append(text) or 0)
    monkeypatch.setattr(tetrix, "wait_game_over", wait_game_over)
    pygame.init()
    config = tetrix.recalculate_derived(tetrix.get_default_config())
    screen = pygame.display.set_mode((config["s_width"], config["s_height"]))
    # если Esc не сработает, кадры кончатся и придёт закрытие окна
    monkeypatch.setattr(pygame.event, "get",
                        lambda: next(events, [pygame.event.Event(pygame.QUIT)]))
    result = tetrix.main(screen, config)
    pygame.quit()
    return result, calls


@pytest.mark.parametrize("frames", [
    [[_key(pygame.K_ESCAPE)]],
    [[_key(pygame.K_p)], [_key(pygame.K_ESCAPE)]],
], ids=["игра", "пауза"])
def test_escape_returns_to_menu(monkeypatch, frames):
    result, calls = _run_game(monkeypatch, frames)
    assert result is True
    assert calls["highscore"] == [0]
    assert calls["config"] == 1
    assert calls["texts"] == []
    assert calls["wait"] == 0


def test_window_close_still_returns_false(monkeypatch):
    result, _calls = _run_game(monkeypatch, [])
    assert result is False
