"""Уровни сложности (issue #35)."""
import json
import os
import random

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.settings_controller import SettingsController
from model.difficulty import Difficulty
from model.game import Game
from model.game_layout import GameLayout
from model.game_rules import GameRules
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore

BEGINNER, INTERMEDIATE, EXPERT, CUSTOM = Difficulty
PRESETS = [(BEGINNER, (10, 20, 1)), (INTERMEDIATE, (15, 25, 3)), (EXPERT, (20, 30, 5))]
LOCKED = ("board_width", "board_height", "start_level")


def values(settings):
    return tuple(getattr(settings, name) for name in LOCKED)


def make(difficulty, **changes):
    settings = Settings(**changes)
    settings.set_difficulty(difficulty)
    return settings


class FakeView:
    """Щелчок всегда попадает в «>» строки row."""

    def __init__(self, row):
        self.row = row

    def hit(self, _position):
        return SettingsController.ROWS.index(self.row), 1


# Выбор уровня

def test_default_is_beginner():
    assert Settings().difficulty == BEGINNER
    assert values(Settings()) == (10, 20, 1)


@pytest.mark.parametrize("difficulty, expected", PRESETS)
def test_preset_is_applied(difficulty, expected):
    assert values(make(difficulty)) == expected


@pytest.mark.parametrize("fast", [False, True])
@pytest.mark.parametrize("direction, expected", [
    (1, [INTERMEDIATE, EXPERT, CUSTOM, BEGINNER]),
    (-1, [CUSTOM, EXPERT, INTERMEDIATE, BEGINNER]),
])
def test_difficulty_goes_round(direction, expected, fast):
    settings, result = Settings(), []
    for _ in expected:
        settings.change("difficulty", direction, fast)
        result.append(settings.difficulty)
    assert result == expected


def test_custom_resets_only_its_own_values():
    settings = make(EXPERT, block_size=20, show_grid=False, language="ru", fall_speed=0.6)
    settings.change("difficulty", 1)
    assert settings == Settings(difficulty=CUSTOM, block_size=20, show_grid=False,
                                language="ru", fall_speed=0.6)


# Блокировка

@pytest.mark.parametrize("name", LOCKED)
@pytest.mark.parametrize("difficulty, expected", PRESETS)
def test_locked_values_do_not_change(difficulty, expected, name):
    settings = make(difficulty)
    assert settings.locked(name)
    for fast in (False, True):
        for direction in (-1, 1):
            settings.change(name, direction, fast)
    assert values(settings) == expected


@pytest.mark.parametrize("difficulty", Difficulty)
def test_free_values_change_on_any_difficulty(difficulty):
    settings = make(difficulty)
    for name in ("block_size", "show_grid", "language"):
        assert not settings.locked(name)
        settings.change(name, 1)
    assert (settings.block_size, settings.show_grid, settings.language) == (35, False, "ru")


@pytest.mark.parametrize("name, expected", [
    ("board_width", 11), ("board_height", 21), ("start_level", 2)])
def test_custom_values_change(name, expected):
    settings = make(CUSTOM)
    settings.change(name, 1)
    assert getattr(settings, name) == expected


def test_start_level_range():
    settings = make(CUSTOM)
    result = []
    for direction, fast in ((-1, False), (1, True), (1, False), (-1, False), (-1, True)):
        settings.change("start_level", direction, fast)
        result.append(settings.start_level)
    assert result == [1, 9, 9, 8, 1]


@pytest.mark.parametrize("row", LOCKED)
def test_keys_and_mouse_do_not_change_locked_rows(monkeypatch, row):
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_NONE)
    settings = make(INTERMEDIATE)
    menu = SettingsController(settings, ScreenLimits(1920, 1080), None, None, FakeView(row))
    menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(0, 0), button=1))
    assert menu.row == row
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT, mod=0))
    assert values(settings) == (15, 25, 3)


# Партия

def test_level_counts_from_start_level():
    rules = GameRules(make(INTERMEDIATE))
    assert [rules.level(lines) for lines in (0, 4, 5, 10)] == [3, 3, 4, 5]
    assert rules.rows_to_next_level(0) == 5


@pytest.mark.parametrize("difficulty, level, speed", [
    (BEGINNER, 1, 0.45), (INTERMEDIATE, 3, 0.35), (EXPERT, 5, 0.25)])
def test_game_starts_at_start_level(difficulty, level, speed):
    game = Game(make(difficulty), random.Random(1))
    assert game.frame_level == level
    assert game.rules.fall_speed(level) == pytest.approx(speed)
    game.begin_frame(int(speed * 1000) - 1)
    assert (game.frame_level, game.current.y) == (level, 0)
    game.begin_frame(2)
    assert game.current.y == 1


# Файл настроек

@pytest.mark.parametrize("difficulty", Difficulty)
def test_difficulty_is_saved_and_loaded(tmp_path, difficulty):
    store, settings = SettingsStore(tmp_path / "config.json"), make(difficulty)
    settings.change("board_width", 1)
    store.save(settings)
    assert json.loads(store.path.read_text(encoding="utf-8"))["difficulty"] == difficulty.value
    assert store.load() == settings


def test_file_of_version_2_0_becomes_custom():
    settings = Settings.from_dict({"board_width": 15, "board_height": 25, "language": "ru"})
    assert settings.difficulty == CUSTOM
    assert values(settings) == (15, 25, 1)


def test_missing_file_is_beginner(tmp_path):
    assert SettingsStore(tmp_path / "no.json").load().difficulty == BEGINNER


@pytest.mark.parametrize("value", ["easy", "", None, 1, True, ["expert"], {}])
def test_bad_difficulty_keeps_board(value):
    settings = Settings.from_dict({"difficulty": value, "board_width": 12})
    assert settings.difficulty == CUSTOM
    assert settings.board_width == 12


@pytest.mark.parametrize("value", [0, 10, -1, True, 2.0, "3", None])
def test_bad_start_level_is_default(value):
    settings = Settings.from_dict(
        {"difficulty": "custom", "start_level": value, "board_width": 12})
    assert values(settings) == (12, 20, 1)


def test_preset_is_stronger_than_file():
    data = {"difficulty": "expert", "board_width": 5, "board_height": 10, "start_level": 1}
    assert values(Settings.from_dict(data)) == (20, 30, 5)


# Размер окна

@pytest.mark.parametrize("difficulty, block", [
    (BEGINNER, 30), (INTERMEDIATE, 26), (EXPERT, 22)])
def test_block_is_reduced_for_small_screen(difficulty, block):
    settings, limits = make(difficulty), ScreenLimits(1366, 768)
    settings.fit_to(limits)
    assert settings.block_size == block
    assert not limits.too_big(GameLayout(settings))
