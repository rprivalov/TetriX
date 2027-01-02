"""Экран настроек в стиле MineSweeper (issue #37)."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.action import Action
from controller.settings_controller import SettingsController
from model.difficulty import Difficulty
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from model.translator import Translator
from view.settings_view import SettingsView
from view.text_painter import TextPainter

I18N_PATH = Path(__file__).resolve().parent.parent / "tetrix_i18n.json"
LEFT, RIGHT, UP, DOWN = pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN
VALUES = SettingsController.ROWS[1:-1]  # все строки, кроме сложности и кнопки


class Menu:
    """Нарисованный экран настроек с клавиатурой и мышью."""

    def __init__(self, folder):
        translator = Translator(I18N_PATH)
        self.settings = Settings(difficulty=Difficulty.CUSTOM)
        self.store = SettingsStore(folder / "config.json")
        self.view = SettingsView(TextPainter(translator, SettingsView.FONT))
        self.controller = SettingsController(
            self.settings, ScreenLimits(5000, 5000), translator, self.store, self.view)
        self.view.draw(pygame.Surface(SettingsView.SIZE), self.settings,
                       SettingsController.ROWS, 0, True)

    def press(self, key, mod=pygame.KMOD_NONE):
        return self.controller.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod))

    def click(self, position, button=1):
        return self.controller.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=button))

    def select(self, row):
        self.controller.selected = SettingsController.ROWS.index(row)


@pytest.fixture
def menu(tmp_path, monkeypatch):
    pygame.font.init()
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_NONE)
    return Menu(tmp_path)


def row_y(row):
    return 110 + 44 * SettingsController.ROWS.index(row)


# Shift: шаг x10

@pytest.mark.parametrize("name, key, expected", [
    ("block_size", RIGHT, [60, 60]),
    ("block_size", LEFT, [15, 15]),
    ("board_width", RIGHT, [20, 30, 30]),
    ("board_width", LEFT, [5, 5]),
    ("board_height", RIGHT, [30, 40, 40]),
    ("board_height", LEFT, [10, 10]),
])
@pytest.mark.parametrize("shift", [pygame.KMOD_LSHIFT, pygame.KMOD_RSHIFT])
def test_shift_is_ten_steps_within_range(menu, name, key, expected, shift):
    menu.select(name)
    result = []
    for _ in expected:
        menu.press(key, shift)
        result.append(getattr(menu.settings, name))
    assert result == expected


@pytest.mark.parametrize("name, expected", [
    ("block_size", 35), ("board_width", 11), ("board_height", 21)])
def test_plain_step(menu, name, expected):
    menu.select(name)
    menu.press(RIGHT)
    assert getattr(menu.settings, name) == expected


@pytest.mark.parametrize("name, expected", [("show_grid", False), ("language", "ru")])
def test_shift_does_not_affect_choices(menu, name, expected):
    menu.select(name)
    menu.press(RIGHT, pygame.KMOD_SHIFT)
    assert getattr(menu.settings, name) == expected


# Мышь

@pytest.mark.parametrize("x, expected", [
    (340, [25, 9, 19, 1, False, "it"]), (560, [35, 11, 21, 2, False, "ru"])])
def test_arrow_click_changes_and_selects_row(menu, x, expected):
    for index, name in enumerate(VALUES, start=1):
        assert menu.click((x, row_y(name))) is None
        assert menu.controller.selected == index
    assert [getattr(menu.settings, name) for name in VALUES] == expected


def test_arrow_click_with_shift(menu, monkeypatch):
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_LSHIFT)
    menu.click((560, row_y("board_width")))
    assert menu.settings.board_width == 20


@pytest.mark.parametrize("position, button", [
    ((100, 154), 1), ((450, 154), 1), ((320, 45), 1), ((5, 5), 1), ((560, 154), 3),
], ids=["название", "значение", "заголовок", "угол", "правая кнопка"])
def test_other_clicks_do_nothing(menu, position, button):
    assert menu.click(position, button) is None
    assert menu.settings == Settings(difficulty=Difficulty.CUSTOM)
    assert menu.controller.selected == 0


def test_start_button_click(menu):
    assert menu.click((320, 442)) == Action.START
    assert menu.click((320, 442), button=3) is None


def test_click_before_first_draw_is_ignored():
    assert SettingsView(None).hit((340, 110)) is None


def test_language_click_is_saved_at_once(menu):
    menu.click((560, row_y("language")))
    assert menu.store.load().language == "ru"
    assert menu.view.text.tr("settings") == "Настройки"


# Клавиатура

def test_selection_goes_round(menu):
    menu.press(UP)
    assert menu.controller.row == "start_game"
    menu.press(DOWN)
    assert menu.controller.row == "difficulty"


@pytest.mark.parametrize("key, action", [
    (pygame.K_RETURN, Action.START), (pygame.K_KP_ENTER, Action.START),
    (pygame.K_ESCAPE, Action.QUIT), (pygame.K_SPACE, None)])
def test_action_keys(menu, key, action):
    assert menu.press(key) == action


# Вид

def test_layout_matches_issue():
    view = SettingsView
    assert view.SIZE[0] == 640
    assert (view.NAME_X, view.LEFT_X, view.VALUE_X, view.RIGHT_X) == (50, 340, 450, 560)
    assert view.ROW_STEP == 44


@pytest.mark.parametrize("show_grid, text", [(True, "On"), (False, "Off")])
def test_grid_value(menu, show_grid, text):
    menu.settings.show_grid = show_grid
    assert menu.view._value(menu.settings, "show_grid") == text
