"""
Тесты для issue #9 «Раздел настроек» — Этап B.
37 тестов: Settings.toggle (3), Settings.change (8), выбор строки (4),
ScreenLimits.max_block_size (5), App.screen_size (1), Settings.fit_to (4),
show_grid валидация (4), Translator.tr (4), line_scores / GameRules.line_score (2),
полный цикл (2).
"""

import types

import pygame
import pytest

from controller.app import App
from controller.settings_controller import SettingsController
from model.difficulty import Difficulty
from model.game_rules import GameRules
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from model.translator import Translator


# =============================================================================
# Settings.toggle — 3 теста
# =============================================================================


class TestToggleSetting:

    # 1. show_grid False → True
    def test_toggle_show_grid_on(self):
        settings = Settings(show_grid=False)
        settings.toggle("show_grid")
        assert settings.show_grid is True

    # 2. show_grid True → False
    def test_toggle_show_grid_off(self):
        settings = Settings(show_grid=True)
        settings.toggle("show_grid")
        assert settings.show_grid is False

    # 3. Остальные настройки не меняются
    def test_toggle_changes_only_one_field(self):
        settings = Settings(show_grid=False)
        settings.toggle("show_grid")
        assert settings == Settings(show_grid=True)


# =============================================================================
# Settings.change — 8 тестов
# =============================================================================


class TestAdjustSetting:

    # 4. block_size 30 + 5 = 35 (шаг 5)
    def test_adjust_increase_block(self):
        settings = Settings(block_size=30, show_grid=False)
        settings.change("block_size", 1)
        assert settings.block_size == 35

    # 5. block_size 30 - 5 = 25
    def test_adjust_decrease_block(self):
        settings = Settings(block_size=30, show_grid=False)
        settings.change("block_size", -1)
        assert settings.block_size == 25

    # 6. block_size 15 - 5 = 15 (clamp к min)
    def test_adjust_min_boundary(self):
        settings = Settings(block_size=15, show_grid=False)
        settings.change("block_size", -1)
        assert settings.block_size == 15

    # 7. block_size 60 + 5 = 60 (clamp к max)
    def test_adjust_max_boundary(self):
        settings = Settings(block_size=60, show_grid=False)
        settings.change("block_size", 1)
        assert settings.block_size == 60

    # 8. board_width 10 + 1 = 11
    def test_adjust_board_width(self):
        settings = Settings(difficulty=Difficulty.CUSTOM, show_grid=False)
        settings.change("board_width", 1)
        assert settings.board_width == 11

    # 9. block_size 33 + 5 = 38 (промежуточное, без округления)
    def test_adjust_value_33(self):
        settings = Settings(block_size=33, show_grid=False)
        settings.change("block_size", 1)
        assert settings.block_size == 38

    # 10. неизвестный ключ → копия config без изменений
    def test_adjust_unknown_key(self):
        settings = Settings(block_size=30, show_grid=False)
        settings.change("nonexistent", 1)
        assert settings == Settings(show_grid=False)

    # 11. Остальные настройки не меняются
    def test_adjust_changes_only_one_field(self):
        settings = Settings()
        settings.change("block_size", 1)
        assert settings == Settings(block_size=35)


# =============================================================================
# Выбор строки — 4 теста
# =============================================================================


class TestMoveSelection:

    # 12-15. семь настроек и кнопка, выбор идёт по кругу
    @pytest.mark.parametrize("selected, key, expected", [
        (0, pygame.K_DOWN, 1),
        (7, pygame.K_DOWN, 0),
        (0, pygame.K_UP, 7),
        (6, pygame.K_DOWN, 7),
    ])
    def test_move(self, selected, key, expected):
        menu = SettingsController(Settings(), None, None, None)
        menu.selected = selected
        menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
        assert menu.selected == expected


# =============================================================================
# ScreenLimits.max_block_size — 5 тестов
# =============================================================================


class TestMaxBlockSize:

    # 16. screen=1920x1080, cols=10, rows=20 → max_block = 49
    def test_max_block_1920x1080_10x20(self):
        result = ScreenLimits(1920, 1080).max_block_size(10, 20)
        assert result == 49

    # 17. screen=1366x768, cols=10, rows=20 → max_block = 33
    def test_max_block_1366x768_10x20(self):
        result = ScreenLimits(1366, 768).max_block_size(10, 20)
        assert result == 33

    # 18. screen=600x400, cols=10, rows=20 → max_block = 15 (минимум)
    def test_max_block_small_screen(self):
        result = ScreenLimits(600, 400).max_block_size(10, 20)
        assert result == 15

    # 19. screen=1920x1080, cols=30, rows=40 → max_block = 24
    def test_max_block_large_board(self):
        result = ScreenLimits(1920, 1080).max_block_size(30, 40)
        assert result == 24

    # 20. screen=800x600, cols=30, rows=40 → formula < 15, функция возвращает 15
    def test_max_block_too_small(self):
        result = ScreenLimits(800, 600).max_block_size(30, 40)
        assert result == 15


# =============================================================================
# App.screen_size — 1 тест
# =============================================================================


class TestGetScreenSize:

    # 21. mock Info with current_w=1920, current_h=1080 → (1920, 1080)
    def test_get_screen_size(self, monkeypatch):
        mock_info = types.SimpleNamespace(current_w=1920, current_h=1080)
        monkeypatch.setattr(pygame.display, "Info", lambda: mock_info)
        assert App.screen_size() == (1920, 1080)


# =============================================================================
# Settings.fit_to — 4 теста
# =============================================================================


class TestClampConfigToScreen:

    # 22. config помещается → без изменений
    def test_clamp_no_change(self):
        config = Settings()
        config.block_size = 20
        config.board_width = 10
        config.board_height = 20
        config.fit_to(ScreenLimits(1920, 1080))
        assert config.block_size == 20
        assert config.board_width == 10
        assert config.board_height == 20

    # 23. block_size=60, screen=600x400, cols=10, rows=20 → block_size уменьшен
    def test_clamp_block_reduced(self):
        config = Settings()
        config.block_size = 60
        config.board_width = 10
        config.board_height = 20
        config.fit_to(ScreenLimits(600, 400))
        assert config.block_size < 60

    # 24. block уменьшён, board_width/height не изменены
    def test_clamp_preserves_other(self):
        config = Settings()
        config.block_size = 60
        config.board_width = 10
        config.board_height = 20
        config.fit_to(ScreenLimits(600, 400))
        assert config.board_width == 10
        assert config.board_height == 20

    # 25. после clamp s_height <= screen_h - 50
    def test_clamp_screensize(self):
        config = Settings()
        config.block_size = 60
        config.board_width = 10
        config.board_height = 20
        config.fit_to(ScreenLimits(600, 400))
        # s_height = board_height * block_size + 50
        s_height = config.board_height * config.block_size + 50
        assert s_height <= 400 - 50


# =============================================================================
# show_grid валидация — 4 теста
# =============================================================================


class TestShowGridValidation:

    # 26. "show_grid": True → валидно
    def test_validate_show_grid_true(self):
        assert Settings.from_dict({"show_grid": True}).show_grid is True

    # 27. "show_grid": False → валидно
    def test_validate_show_grid_false(self):
        assert Settings.from_dict({"show_grid": False}).show_grid is False

    # 28. "show_grid": "yes" → значение по умолчанию
    def test_validate_show_grid_string(self):
        assert Settings.from_dict({"show_grid": "yes"}).show_grid is True

    # 29. "show_grid": 1 → значение по умолчанию (не bool)
    def test_validate_show_grid_int(self):
        assert Settings.from_dict({"show_grid": 1}).show_grid is True


# =============================================================================
# Translator.tr — 4 теста
# =============================================================================


@pytest.fixture
def tr(tmp_path):
    """Переводчик без файла: встроенный английский."""
    return Translator(tmp_path / "no.json").tr


class TestTr:

    # 30. tr("settings") → "Settings"
    def test_tr_known_key(self, tr):
        assert tr("settings") == "Settings"

    # 31. tr("nonexistent") → "nonexistent"
    def test_tr_unknown_key(self, tr):
        assert tr("nonexistent") == "nonexistent"

    # 32. tr("start_game") → "Start Game"
    def test_tr_start_game(self, tr):
        assert tr("start_game") == "Start Game"

    # 33. tr("hint") не содержит ↑↓←→
    def test_tr_no_arrows(self, tr):
        result = tr("hint")
        assert "↑" not in result
        assert "↓" not in result
        assert "←" not in result
        assert "→" not in result


# =============================================================================
# line_scores и GameRules.line_score — 2 теста
# =============================================================================


class TestLineScores:

    # 34. [True, 300, 500, 800] → откат к DEFAULT (bool в элементах)
    def test_validate_line_scores_with_bool(self):
        raw = {"line_scores": [True, 300, 500, 800]}
        result = Settings.from_dict(raw)
        assert result.line_scores == [100, 300, 500, 800]

    # 35. GameRules.line_score(0) → 0
    def test_line_clear_score_zero(self):
        assert GameRules(Settings()).line_score(0) == 0


# =============================================================================
# Полный цикл — 2 теста
# =============================================================================


class TestFullCycle:

    # 36. save → load → show_grid сохранён
    def test_roundtrip_with_show_grid(self, tmp_path):
        config = Settings()
        config.show_grid = False
        path = tmp_path / "settings.json"
        SettingsStore(str(path)).save(config)
        loaded = SettingsStore(str(path)).load()
        assert loaded == config

    # 37. clamp → save → load → clamp значение записано (то, что на экране)
    def test_clamp_then_save_load(self, tmp_path):
        config = Settings()
        config.block_size = 60
        config.board_width = 10
        config.board_height = 20
        config.fit_to(ScreenLimits(600, 400))
        path = tmp_path / "clamped.json"
        SettingsStore(str(path)).save(config)
        loaded = SettingsStore(str(path)).load()
        assert loaded.block_size == config.block_size
