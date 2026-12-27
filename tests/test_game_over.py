"""Тест конца игры: после проигрыша выводится надпись Game Over (issue #19)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

import tetrix


def test_game_over_texts_are_shown(monkeypatch):
    shown = []
    monkeypatch.setattr(tetrix, "check_lost", lambda positions: True)
    monkeypatch.setattr(tetrix, "read_highscore", lambda *a, **k: 0)
    monkeypatch.setattr(tetrix, "save_highscore", lambda *a, **k: None)
    monkeypatch.setattr(tetrix, "save_config", lambda *a, **k: None)
    monkeypatch.setattr(tetrix, "draw_text_middle",
                        lambda surface, text, *a, **k: shown.append(text) or 0)
    monkeypatch.setattr(tetrix, "wait_game_over", lambda: True)
    pygame.init()
    config = tetrix.recalculate_derived(tetrix.get_default_config())
    screen = pygame.display.set_mode((config["s_width"], config["s_height"]))

    assert tetrix.main(screen, config) is True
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
    assert tetrix.game_over_finished(elapsed, key_pressed) is finished


def _fake_wait(monkeypatch, ticks, events):
    ticks, events = iter(ticks), iter(events)
    monkeypatch.setattr(pygame.time, "get_ticks", lambda: next(ticks))
    monkeypatch.setattr(pygame.event, "get", lambda: next(events))
    monkeypatch.setattr(pygame.event, "clear", lambda: None)


def test_wait_ends_on_key(monkeypatch):
    key = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)
    _fake_wait(monkeypatch, [0, 1000], [[key]])
    assert tetrix.wait_game_over() is True


def test_wait_ends_on_timeout(monkeypatch):
    _fake_wait(monkeypatch, [0, 1000, 30000], [[], []])
    assert tetrix.wait_game_over() is True


def test_wait_window_closed(monkeypatch):
    _fake_wait(monkeypatch, [0, 100], [[pygame.event.Event(pygame.QUIT)]])
    assert tetrix.wait_game_over() is False
