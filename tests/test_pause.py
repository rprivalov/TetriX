"""Пауза и отсчёт времени падения."""
import random

import pytest

from model.game import Game
from model.settings import Settings


@pytest.fixture
def game():
    return Game(Settings(), random.Random(1))


# Переключение паузы

def test_game_starts_without_pause(game):
    assert game.paused is False


def test_toggle_pause(game):
    game.toggle_pause()
    assert game.paused is True


def test_toggle_pause_twice(game):
    game.toggle_pause()
    game.toggle_pause()
    assert game.paused is False


# Время падения: кадр добавляет delta_ms, на паузе время обнуляется

@pytest.mark.parametrize("paused, fall_time, delta_ms, expected", [
    (True, 100.0, 50.0, 0.0),
    (False, 100.0, 50.0, 150.0),
    (False, 0.0, 0.0, 0.0),
    (True, 100.0, 0.0, 0.0),
])
def test_fall_time(game, paused, fall_time, delta_ms, expected):
    game.paused, game.fall_time = paused, fall_time
    game.begin_frame(delta_ms)
    assert game.fall_time == pytest.approx(expected)
