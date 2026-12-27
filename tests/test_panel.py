"""Тесты мест для текста игровой панели (issue #19)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

import tetrix

LINE_HEIGHT = 42  # высота строки шрифта панели (comicsans 30)
SHAPE_ROWS = 4    # фигуры в начальном повороте занимают строки до 4-й


def test_constants():
    assert tetrix.PANEL_SLOTS == 10
    assert tetrix.NEXT_SHAPE_SLOT == 11
    assert tetrix.PANEL_SLOT_STEP == 37


def test_explicit_slot_moves_pointer():
    cursor = tetrix.SlotCursor()
    assert cursor.take(5) == 5
    assert cursor.take() == 6


def test_sequential_slots():
    cursor = tetrix.SlotCursor()
    assert [cursor.take() for _ in range(10)] == list(range(1, 11))


def test_reset_repeats_sequence_each_frame():
    cursor = tetrix.SlotCursor()
    frames = []
    for _ in range(2):
        cursor.reset()
        frames.append([cursor.take() for _ in range(8)])
    assert frames[0] == frames[1] == list(range(1, 9))


@pytest.mark.parametrize("slot", [0, -1, 12, 2.5, "1", True])
def test_invalid_slot(slot):
    with pytest.raises(ValueError):
        tetrix.resolve_slot(1, slot)


def test_auto_slot_after_last_raises():
    cursor = tetrix.SlotCursor()
    for _ in range(10):
        cursor.take()
    with pytest.raises(ValueError):
        cursor.take()


def test_reserved_slot_keeps_pointer():
    cursor = tetrix.SlotCursor()
    assert cursor.take() == 1
    assert cursor.take(11) == 11
    assert cursor.take() == 2


def test_slot_positions_are_distinct():
    positions = [tetrix.slot_position(n, (410, 110), 37) for n in range(1, 12)]
    assert len(set(positions)) == 11
    assert positions == [(410, 110 + 37 * i) for i in range(11)]


def test_next_shape_fits_default_window():
    config = tetrix.recalculate_derived(tetrix.get_default_config())
    _x, y = tetrix.slot_position(
        tetrix.NEXT_SHAPE_SLOT, config["dashb_xy"], tetrix.PANEL_SLOT_STEP
    )
    bottom = y + LINE_HEIGHT + SHAPE_ROWS * config["block_size"]
    assert bottom <= config["s_height"]


@pytest.mark.parametrize("key, text", [
    ("high_score", "High Score"),
    ("your_score", "Your Score"),
    ("level", "Current Level"),
    ("lines", "Lines cleared"),
    ("next_shape", "Next Shape"),
    ("paused", "Paused"),
])
def test_panel_texts_unchanged(key, text):
    assert tetrix.tr(key) == text


def test_other_layout():
    cursor = tetrix.SlotCursor(count=4, reserved=())
    slots = [cursor.take() for _ in range(4)]
    assert slots == [1, 2, 3, 4]
    ys = [tetrix.slot_position(n, (270, 180), 55)[1] for n in slots]
    assert ys == [180, 235, 290, 345]
    with pytest.raises(ValueError):
        cursor.take()


@pytest.mark.parametrize("block_size", [15, 30, 60])
@pytest.mark.parametrize("shape_index", range(7))
def test_next_shape_is_centered(shape_index, block_size):
    form = tetrix.shapes[shape_index][0]
    area = tetrix.preview_area(410, 522, 173, block_size)
    x, y = tetrix.shape_offset(form, block_size, area)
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
    assert tetrix.preview_area(410, 522, 172, 30) == (436, 522, 120, 120)


def test_pause_is_centered_on_field():
    assert tetrix.pause_position((200, 80), (50, 25, 300, 600)) == (100, 285)


def test_pause_stays_inside_window_on_narrow_field():
    x, _y = tetrix.pause_position((200, 80), (50, 25, 75, 150))
    assert x == 0


# Этап B: экран настроек

@pytest.mark.parametrize("slot, y", [(1, 180), (2, 225), (3, 270), (4, 315)])
def test_settings_field_positions(slot, y):
    assert tetrix.settings_field_positions(slot, 180) == ((210, y), (410, y))


@pytest.mark.parametrize("selected, key", [
    (0, "hint_change"),
    (1, "hint_change"),
    (2, "hint_change"),
    (3, "hint_toggle"),
    (4, "hint_change"),
    (5, "hint_start"),
])
def test_settings_hint_for_selection(selected, key):
    assert tetrix.settings_hint_key(selected, tetrix.SETTINGS_FIELDS) == key


def test_settings_table_is_centered():
    frame_left = tetrix.SETTINGS_NAME_X - 10
    assert frame_left + 300 // 2 == tetrix.SETTINGS_WIN_W // 2
