"""Тесты мест для текста игровой панели (issue #19)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from controller.settings_controller import SettingsController
from model.game_layout import GameLayout
from model.piece import Piece
from model.settings import Settings
from model.slot_cursor import SlotCursor
from model.translator import Translator
from view.settings_view import SettingsView

LINE_HEIGHT = 42  # высота строки шрифта панели (comicsans 30)
SHAPE_ROWS = 4    # фигуры в начальном повороте занимают строки до 4-й


def panel_cursor():
    layout = GameLayout(Settings())
    return SlotCursor(layout.panel_position, layout.PANEL_SLOT_STEP,
                      layout.PANEL_SLOTS, (layout.NEXT_SHAPE_SLOT,))


def test_constants():
    assert GameLayout.PANEL_SLOTS == 10
    assert GameLayout.NEXT_SHAPE_SLOT == 11
    assert GameLayout.PANEL_SLOT_STEP == 37


def test_explicit_slot_moves_pointer():
    cursor = panel_cursor()
    assert cursor.take(5) == 5
    assert cursor.take() == 6


def test_sequential_slots():
    cursor = panel_cursor()
    assert [cursor.take() for _ in range(10)] == list(range(1, 11))


def test_reset_repeats_sequence_each_frame():
    cursor = panel_cursor()
    frames = []
    for _ in range(2):
        cursor.reset()
        frames.append([cursor.take() for _ in range(8)])
    assert frames[0] == frames[1] == list(range(1, 9))


@pytest.mark.parametrize("slot", [0, -1, 12, 2.5, "1", True])
def test_invalid_slot(slot):
    with pytest.raises(ValueError):
        panel_cursor().take(slot)


def test_auto_slot_after_last_raises():
    cursor = panel_cursor()
    for _ in range(10):
        cursor.take()
    with pytest.raises(ValueError):
        cursor.take()


def test_reserved_slot_keeps_pointer():
    cursor = panel_cursor()
    assert cursor.take() == 1
    assert cursor.take(11) == 11
    assert cursor.take() == 2


def test_slot_positions_are_distinct():
    positions = [panel_cursor().position(n) for n in range(1, 12)]
    assert len(set(positions)) == 11
    assert positions == [(410, 110 + 37 * i) for i in range(11)]


def test_next_shape_fits_default_window():
    layout = GameLayout(Settings())
    _x, y = panel_cursor().position(layout.NEXT_SHAPE_SLOT)
    bottom = y + LINE_HEIGHT + SHAPE_ROWS * layout.block_size
    assert bottom <= layout.height


@pytest.mark.parametrize("key, text", [
    ("high_score", "High Score"),
    ("your_score", "Your Score"),
    ("level", "Current Level"),
    ("lines", "Lines cleared"),
    ("next_shape", "Next Shape"),
    ("paused", "Paused"),
])
def test_panel_texts_unchanged(tmp_path, key, text):
    assert Translator(tmp_path / "no.json").tr(key) == text


def test_other_layout():
    cursor = SlotCursor((270, 180), 55, count=4)
    slots = [cursor.take() for _ in range(4)]
    assert slots == [1, 2, 3, 4]
    ys = [cursor.position(n)[1] for n in slots]
    assert ys == [180, 235, 290, 345]
    with pytest.raises(ValueError):
        cursor.take()


@pytest.mark.parametrize("block_size", [15, 30, 60])
@pytest.mark.parametrize("shape_index", range(7))
def test_next_shape_is_centered(shape_index, block_size):
    form = Piece.SHAPES[shape_index][0]
    layout = GameLayout(Settings(block_size=block_size))
    area = layout.preview_area(410, 522, 173)
    x, y = layout.shape_offset(form, area)
    cells = [(j, i) for i, line in enumerate(form)
             for j, cell in enumerate(line) if cell == "0"]
    left = x + min(j for j, _ in cells) * block_size
    right = x + (max(j for j, _ in cells) + 1) * block_size
    top = y + min(i for _, i in cells) * block_size
    bottom = y + (max(i for _, i in cells) + 1) * block_size
    ax, ay, aw, ah = area
    assert ax <= left and right <= ax + aw
    assert ay <= top and bottom <= ay + ah
    assert abs((left - ax) - (ax + aw - right)) <= 1
    assert abs((top - ay) - (ay + ah - bottom)) <= 1


def test_preview_area_is_centered_under_label():
    assert GameLayout(Settings()).preview_area(410, 522, 172) == (436, 522, 120, 120)


def test_pause_is_centered_on_field():
    assert GameLayout(Settings()).overlay_position((200, 80)) == (100, 285)


def test_wide_pause_stays_inside_window():
    x, _y = GameLayout(Settings()).overlay_position((700, 80))
    assert x == 0


# Этап B: экран настроек

@pytest.mark.parametrize("slot, y", [(1, 180), (2, 225), (3, 270), (4, 315)])
def test_settings_field_positions(slot, y):
    assert SettingsView(None).row_positions(slot, 180) == ((210, y), (410, y))


@pytest.mark.parametrize("selected, key", [
    (0, "hint_change"),
    (1, "hint_change"),
    (2, "hint_change"),
    (3, "hint_toggle"),
    (4, "hint_change"),
    (5, "hint_start"),
])
def test_settings_hint_for_selection(selected, key):
    menu = SettingsController(Settings(), None, None, None)
    menu.selected = selected
    assert menu.hint_key == key


def test_settings_table_is_centered():
    frame_left = SettingsView.NAME_X - 10
    assert frame_left + SettingsView.ROW_WIDTH // 2 == SettingsView.SIZE[0] // 2
