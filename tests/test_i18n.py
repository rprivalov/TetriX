"""Тесты интернационализации (issue #10)."""
import json
import os
import shutil
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

import tetrix
from controller.app import App
from controller.settings_controller import SettingsController
from model.game_layout import GameLayout
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from model.slot_cursor import SlotCursor
from model.translator import Translator
from view.settings_view import SettingsView
from view.text_painter import TextPainter

I18N_PATH = Path(tetrix.__file__).resolve().parent / "tetrix_i18n.json"
CODES = ["en", "ru", "fr", "de", "es", "it"]


@pytest.fixture
def translator():
    return Translator(I18N_PATH)


def from_data(tmp_path, data, language="ru"):
    """Переводчик с файлом data на языке language."""
    result = Translator(write(tmp_path, data))
    result.set_language(language)
    return result


def read_file():
    with open(I18N_PATH, encoding="utf-8") as f:
        return json.load(f)


def write(tmp_path, data):
    path = tmp_path / "i18n.json"
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")
    return str(path)


# Файл переводов

def test_file_is_next_to_program():
    app = App(I18N_PATH.parent, "test")
    assert list(app.translator.texts) == CODES


def test_file_has_six_languages():
    assert list(read_file()) == CODES
    assert list(Settings.LANGUAGES) == list(SettingsView.LANGUAGE_NAMES) == CODES


@pytest.mark.parametrize("code", CODES)
def test_language_has_all_ids(code):
    texts = read_file()[code]
    assert set(texts) == set(Translator.BUILTIN)
    assert all(isinstance(v, str) and v.strip() for v in texts.values())


def test_file_english_matches_builtin():
    assert read_file()["en"] == Translator.BUILTIN


def test_program_name_is_not_translated():
    for texts in read_file().values():
        assert TextPainter.TITLE not in texts.values()


# Смена языка и запасной английский

def test_switch_language(translator):
    translator.set_language("ru")
    assert translator.tr("settings") == "Настройки"
    translator.set_language("en")
    assert translator.tr("settings") == "Settings"


@pytest.mark.parametrize("code", ["xx", "", None, 5])
def test_unknown_language_is_english(translator, code):
    translator.set_language("ru")
    translator.set_language(code)
    assert translator.language == "en"


def test_missing_translation_falls_back_to_english(tmp_path):
    translator = from_data(tmp_path, {
        "en": {"paused": "Paused from file"}, "ru": {"settings": "Настройки"},
    })
    assert translator.tr("paused") == "Paused from file"
    assert translator.tr("level") == "Current Level"
    assert translator.tr("nonexistent") == "nonexistent"


@pytest.mark.parametrize("data", [
    "{bad json", "[1, 2]", '"text"', {"ru": "text"},
    {"ru": {"settings": ""}}, {"ru": {"settings": 7}},
])
def test_broken_file_is_english(tmp_path, data):
    assert from_data(tmp_path, data).tr("settings") == "Settings"


def test_missing_file_is_english(tmp_path):
    translator = Translator(tmp_path / "no.json")
    translator.set_language("ru")
    assert translator.tr("settings") == "Settings"


def test_file_with_bom(tmp_path):
    path = tmp_path / "bom.json"
    path.write_text('{"ru": {"settings": "Настройки"}}', encoding="utf-8-sig")
    translator = Translator(path)
    translator.set_language("ru")
    assert translator.tr("settings") == "Настройки"


# Настройки

@pytest.mark.parametrize("current, direction, expected", [
    ("en", 1, "ru"), ("ru", 1, "fr"), ("it", 1, "en"), ("en", -1, "it"),
])
def test_adjust_language(current, direction, expected):
    settings = Settings(language=current)
    settings.change("language", direction)
    assert settings == Settings(language=expected)


def test_language_row_is_after_grid():
    assert SettingsController.ROWS[-3:] == ("show_grid", "language", "start_game")


def test_default_language():
    assert Settings().language == "en"
    assert Settings.from_dict({"block_size": 30}).language == "en"


def test_validate_known_language():
    assert Settings.from_dict({"language": "ru"}).language == "ru"


@pytest.mark.parametrize("value", ["xx", 5, True, None, ["ru"]])
def test_validate_bad_language(value):
    assert Settings.from_dict({"language": value}).language == "en"


def test_language_is_saved_and_loaded(tmp_path):
    store = SettingsStore(tmp_path / "config.json")
    store.save(Settings(language="de"))
    assert store.load().language == "de"


def press_right(translator, tmp_path, row):
    """Нажимает стрелку вправо на строке row."""
    store, settings = SettingsStore(tmp_path / "config.json"), Settings()
    menu = SettingsController(settings, ScreenLimits(1920, 1080), translator, store)
    menu.selected = menu.ROWS.index(row)
    menu.handle_event(key(pygame.K_RIGHT))
    return store, settings


def test_language_change_is_saved_at_once(translator, tmp_path):
    store, settings = press_right(translator, tmp_path, "language")
    assert settings.language == "ru"
    assert store.load().language == "ru"
    assert translator.tr("settings") == "Настройки"


def test_other_change_is_not_saved_at_once(translator, tmp_path):
    store, settings = press_right(translator, tmp_path, "block_size")
    assert settings.block_size == 35
    assert not store.path.exists()


def run_menu(monkeypatch, tmp_path, frames):
    """Запускает меню настроек с заданными событиями по кадрам."""
    shutil.copy(I18N_PATH, tmp_path)
    events = iter(frames)
    monkeypatch.setattr(App, "play", lambda app: False)
    monkeypatch.setattr(pygame.event, "get",
                        lambda: next(events, [pygame.event.Event(pygame.QUIT)]))
    app = App(tmp_path, "test")
    app.run()
    return app.store


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0)


@pytest.mark.parametrize("last", [
    pygame.event.Event(pygame.QUIT), key(pygame.K_ESCAPE), key(pygame.K_RETURN),
], ids=["окно", "esc", "запуск"])
def test_menu_exit_saves_settings(monkeypatch, tmp_path, last):
    store = run_menu(monkeypatch, tmp_path, [[key(pygame.K_DOWN), key(pygame.K_RIGHT)], [last]])
    assert store.load().block_size == 35


def test_menu_applies_saved_language(monkeypatch, tmp_path):
    used = []
    SettingsStore(tmp_path / "tetrix_config.json").save(Settings(language="fr"))
    monkeypatch.setattr(SettingsView, "draw",
                        lambda view, *args: used.append(view.text.tr("settings")))
    run_menu(monkeypatch, tmp_path, [])
    assert used == ["Paramètres"]


# Длинные надписи

def fake_measure(text, size):
    return len(text) * size


@pytest.mark.parametrize("max_width, expected", [(400, 30), (200, 20), (10, 14)])
def test_fit_font_size(max_width, expected):
    size = TextPainter.fit_size(fake_measure, "x" * 10, max_width, 30, 14)
    assert size == expected


@pytest.mark.parametrize("font_name", [TextPainter.FONT, SettingsView.FONT])
@pytest.mark.parametrize("code", CODES)
def test_texts_fit_their_places(translator, code, font_name):
    pygame.font.init()
    translator.set_language(code)
    painter = TextPainter(translator, font_name)
    assert set(TextPainter.PLACES) == set(Translator.BUILTIN)
    for key_id, (size, bold, italic, width) in TextPainter.PLACES.items():
        text = translator.tr(key_id)
        if key_id == "your_score":
            text = f"{text}: 999999"  # так же выводится после конца игры
        font = painter.fit(text, size, width, bold, italic)
        assert font.size(text)[0] <= width, f"{code}: {key_id}"


@pytest.mark.parametrize("code", CODES)
def test_language_names_fit(translator, code):
    pygame.font.init()
    name, width = SettingsView.LANGUAGE_NAMES[code], SettingsView.VALUE_WIDTH
    font = TextPainter(translator, SettingsView.FONT).fit(name, 24, width)
    assert font.size(name)[0] <= width


# Минимальный размер окна игры

@pytest.mark.parametrize("width", [5, 10, 30])
@pytest.mark.parametrize("height", [10, 20, 40])
@pytest.mark.parametrize("block", [15, 30, 60])
def test_window_holds_panel_and_overlays(width, height, block):
    layout = GameLayout(Settings(
        board_width=width, board_height=height, block_size=block))
    assert layout.width >= 700
    assert layout.height >= 650
    # под надписью следующей фигуры помещается фигура 4x4
    _x, y = SlotCursor(layout.panel_position, layout.PANEL_SLOT_STEP,
                       layout.PANEL_SLOTS).position(layout.NEXT_SHAPE_SLOT)
    assert y + 42 + layout.PREVIEW_CELLS * block <= layout.height
    # панель правее поля и не уже своих надписей
    assert layout.panel_position[0] >= layout.field_x + layout.field_width
    assert layout.width - layout.panel_position[0] >= TextPainter.PANEL_WIDTH
    assert layout.overlay_width >= TextPainter.OVERLAY_WIDTH


def test_small_field_is_centered_in_reserved_space():
    layout = GameLayout(Settings(board_width=5, board_height=10, block_size=15))
    assert layout.field_x + layout.field_width // 2 in (199, 200)
    assert layout.field_y == (layout.height - layout.field_height) // 2


def test_default_layout_is_unchanged():
    layout = GameLayout(Settings())
    assert layout.window_size == (700, 650)
    assert (layout.field_x, layout.field_y) == (50, 25)
    assert layout.panel_position == (410, 110)


def test_big_blocks_are_reduced_to_fit_screen():
    settings = Settings(board_height=10, block_size=60)
    settings.fit_to(ScreenLimits(1366, 768))
    assert GameLayout(settings).height <= 768
