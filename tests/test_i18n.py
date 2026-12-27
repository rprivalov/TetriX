"""Тесты интернационализации (issue #10)."""
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

import tetrix

CODES = ["en", "ru", "fr", "de", "es", "it"]


@pytest.fixture(autouse=True)
def reset_language():
    """Каждый тест начинается и заканчивается встроенным английским."""
    tetrix.TRANSLATIONS.clear()
    tetrix.set_language("en")
    yield
    tetrix.TRANSLATIONS.clear()
    tetrix.set_language("en")


def read_file():
    with open(tetrix.I18N_PATH, encoding="utf-8") as f:
        return json.load(f)


def write(tmp_path, data):
    path = tmp_path / "i18n.json"
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")
    return str(path)


def default_config(**changes):
    config = tetrix.get_default_config()
    config.update(changes)
    return config


# Файл переводов

def test_file_is_next_to_program():
    folder = os.path.dirname(os.path.abspath(tetrix.__file__))
    assert tetrix.I18N_PATH == os.path.join(folder, "tetrix_i18n.json")


def test_file_has_six_languages():
    assert list(read_file()) == CODES
    assert list(tetrix.LANGUAGES) == CODES


@pytest.mark.parametrize("code", CODES)
def test_language_has_all_ids(code):
    texts = read_file()[code]
    assert set(texts) == set(tetrix.STRINGS["en"])
    assert all(isinstance(v, str) and v.strip() for v in texts.values())


def test_file_english_matches_builtin():
    assert read_file()["en"] == tetrix.STRINGS["en"]


def test_program_name_is_not_translated():
    for texts in read_file().values():
        assert tetrix.PROGRAM_NAME not in texts.values()


# Смена языка и запасной английский

def test_switch_language():
    tetrix.load_translations()
    tetrix.set_language("ru")
    assert tetrix.tr("settings") == "Настройки"
    tetrix.set_language("en")
    assert tetrix.tr("settings") == "Settings"


@pytest.mark.parametrize("code", ["xx", "", None, 5])
def test_unknown_language_is_english(code):
    assert tetrix.set_language(code) == "en"


def test_missing_translation_falls_back_to_english(tmp_path):
    tetrix.load_translations(write(tmp_path, {
        "en": {"paused": "Paused from file"}, "ru": {"settings": "Настройки"},
    }))
    tetrix.set_language("ru")
    assert tetrix.tr("paused") == "Paused from file"
    assert tetrix.tr("level") == "Current Level"
    assert tetrix.tr("nonexistent") == "nonexistent"


@pytest.mark.parametrize("data", [
    "{bad json", "[1, 2]", '"text"', {"ru": "text"},
    {"ru": {"settings": ""}}, {"ru": {"settings": 7}},
])
def test_broken_file_is_english(tmp_path, data):
    tetrix.load_translations(write(tmp_path, data))
    tetrix.set_language("ru")
    assert tetrix.tr("settings") == "Settings"


def test_missing_file_is_english(tmp_path):
    tetrix.load_translations(str(tmp_path / "no.json"))
    tetrix.set_language("ru")
    assert tetrix.tr("settings") == "Settings"


def test_file_with_bom(tmp_path):
    path = tmp_path / "bom.json"
    path.write_text('{"ru": {"settings": "Настройки"}}', encoding="utf-8-sig")
    tetrix.load_translations(str(path))
    tetrix.set_language("ru")
    assert tetrix.tr("settings") == "Настройки"


# Настройки

@pytest.mark.parametrize("current, direction, expected", [
    ("en", 1, "ru"), ("ru", 1, "fr"), ("it", 1, "en"), ("en", -1, "it"),
])
def test_adjust_language(current, direction, expected):
    config = default_config(language=current)
    result = tetrix.adjust_setting(config, "language", direction)
    assert result["language"] == expected
    assert config["language"] == current


def test_language_row_is_after_grid():
    keys = [field[0] for field in tetrix.SETTINGS_FIELDS]
    assert keys[-2:] == ["show_grid", "language"]
    assert tetrix.settings_hint_key(4, tetrix.SETTINGS_FIELDS) == "hint_change"


def test_default_language():
    assert tetrix.DEFAULT_CONFIG["language"] == "en"
    assert tetrix.validate_config({"block_size": 30})["language"] == "en"


def test_validate_known_language():
    assert tetrix.validate_config({"language": "ru"})["language"] == "ru"


@pytest.mark.parametrize("value", ["xx", 5, True, None, ["ru"]])
def test_validate_bad_language(value):
    assert tetrix.validate_config({"language": value})["language"] == "en"


def test_language_is_saved_and_loaded(tmp_path):
    path = str(tmp_path / "config.json")
    tetrix.save_config(default_config(language="de"), path)
    assert tetrix.load_config(path)["language"] == "de"


def test_language_change_is_saved_at_once(tmp_path):
    path = str(tmp_path / "config.json")
    tetrix.load_translations()
    result = tetrix.change_setting(default_config(), "language", 1, path)
    assert result["language"] == "ru"
    assert tetrix.load_config(path)["language"] == "ru"
    assert tetrix.tr("settings") == "Настройки"


def test_other_change_is_not_saved_at_once(tmp_path):
    path = tmp_path / "config.json"
    result = tetrix.change_setting(default_config(), "block_size", 1, str(path))
    assert result["block_size"] == 35
    assert not path.exists()


def run_menu(monkeypatch, tmp_path, frames):
    """Запускает меню настроек с заданными событиями по кадрам."""
    path = str(tmp_path / "config.json")
    events = iter(frames)
    monkeypatch.setattr(tetrix, "CONFIG_PATH", path)
    monkeypatch.setattr(tetrix, "run_game_session", lambda config: False)
    monkeypatch.setattr(pygame.event, "get",
                        lambda: next(events, [pygame.event.Event(pygame.QUIT)]))
    tetrix.main_menu()
    return path


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code)


@pytest.mark.parametrize("last", [
    pygame.event.Event(pygame.QUIT), key(pygame.K_ESCAPE), key(pygame.K_RETURN),
], ids=["окно", "esc", "запуск"])
def test_menu_exit_saves_settings(monkeypatch, tmp_path, last):
    path = run_menu(monkeypatch, tmp_path, [[key(pygame.K_RIGHT)], [last]])
    assert tetrix.load_config(path)["block_size"] == 35


def test_menu_applies_saved_language(monkeypatch, tmp_path):
    tetrix.save_config(default_config(language="fr"), str(tmp_path / "config.json"))
    run_menu(monkeypatch, tmp_path, [])
    assert tetrix.tr("settings") == "Paramètres"


# Длинные надписи

def fake_measure(text, size):
    return len(text) * size


@pytest.mark.parametrize("max_width, expected", [(400, 30), (200, 20), (10, 14)])
def test_fit_font_size(max_width, expected):
    size = tetrix.fit_font_size(fake_measure, "x" * 10, max_width, 30, 14)
    assert size == expected


@pytest.mark.parametrize("code", CODES)
def test_texts_fit_their_places(code):
    pygame.font.init()
    tetrix.load_translations()
    tetrix.set_language(code)
    assert set(tetrix.TEXT_PLACES) == set(tetrix.STRINGS["en"])
    for key_id, (size, bold, italic, width) in tetrix.TEXT_PLACES.items():
        text = tetrix.tr(key_id)
        if key_id == "your_score":
            text = f"{text}: 999999"  # так же выводится после конца игры
        font = tetrix.fit_font(text, size, width, bold, italic)
        assert font.size(text)[0] <= width, f"{code}: {key_id}"


@pytest.mark.parametrize("code", CODES)
def test_language_names_fit(code):
    pygame.font.init()
    name = tetrix.LANGUAGES[code]
    font = tetrix.fit_font(name, 24, tetrix.LANGUAGE_VALUE_WIDTH)
    assert font.size(name)[0] <= tetrix.LANGUAGE_VALUE_WIDTH


# Минимальный размер окна игры

@pytest.mark.parametrize("width", [5, 10, 30])
@pytest.mark.parametrize("height", [10, 20, 40])
@pytest.mark.parametrize("block", [15, 30, 60])
def test_window_holds_panel_and_overlays(width, height, block):
    config = tetrix.recalculate_derived(default_config(
        board_width=width, board_height=height, block_size=block))
    assert config["s_width"] >= 700
    assert config["s_height"] >= 650
    # под надписью следующей фигуры помещается фигура 4x4
    _x, y = tetrix.slot_position(
        tetrix.NEXT_SHAPE_SLOT, config["dashb_xy"], tetrix.PANEL_SLOT_STEP)
    assert y + 42 + tetrix.PREVIEW_CELLS * block <= config["s_height"]
    # панель правее поля и не уже своих надписей
    assert config["dashb_xy"][0] >= config["top_left_x"] + config["play_width"]
    assert config["s_width"] - config["dashb_xy"][0] >= tetrix.PANEL_TEXT_WIDTH
    assert tetrix.overlay_width(config) >= tetrix.OVERLAY_TEXT_WIDTH


def test_small_field_is_centered_in_reserved_space():
    config = tetrix.recalculate_derived(default_config(
        board_width=5, board_height=10, block_size=15))
    assert config["top_left_x"] + config["play_width"] // 2 in (199, 200)
    assert config["top_left_y"] == (config["s_height"] - config["play_height"]) // 2


def test_default_layout_is_unchanged():
    config = tetrix.recalculate_derived(default_config())
    assert (config["s_width"], config["s_height"]) == (700, 650)
    assert (config["top_left_x"], config["top_left_y"]) == (50, 25)
    assert config["dashb_xy"] == (410, 110)


def test_big_blocks_are_reduced_to_fit_screen():
    config = default_config(board_height=10, block_size=60)
    result = tetrix.clamp_config_to_screen(config, 1366, 768)
    assert tetrix.recalculate_derived(result)["s_height"] <= 768