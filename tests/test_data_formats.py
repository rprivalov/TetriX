"""Форматы файлов и размеры окна, которые сохраняет рефакторинг (issue #33)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.app import App
from model.game_layout import GameLayout
from model.highscore_store import HighscoreStore
from model.screen_limits import ScreenLimits
from model.settings import Settings
from model.settings_store import SettingsStore
from view.settings_view import SettingsView

CONFIG_TEXT = """{
  "difficulty": "beginner",
  "block_size": 30,
  "board_width": 10,
  "board_height": 20,
  "start_level": 1,
  "show_grid": true,
  "language": "en",
  "fall_speed": 0.45,
  "level_speed_step": 0.05,
  "min_fall_speed": 0.05,
  "rows_per_level": 5,
  "hard_drop_points": 2,
  "line_scores": [
    100,
    300,
    500,
    800
  ]
}"""


def test_config_with_bom_is_replaced_by_defaults(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"block_size": 20}', encoding="utf-8-sig")
    assert SettingsStore(path).load().block_size == 30


def test_config_file_text(tmp_path):
    path = tmp_path / "config.json"
    SettingsStore(path).save(Settings())
    assert path.read_text(encoding="utf-8") == CONFIG_TEXT


def test_highscore_file_text(tmp_path):
    path = tmp_path / "highscore.json"
    HighscoreStore(path).save(7)
    assert path.read_text(encoding="utf-8") == '{"high_score": 7}'


def test_block_is_reduced_for_screen():
    settings = Settings(board_width=10, board_height=10, block_size=60)
    settings.fit_to(ScreenLimits(1366, 768))
    assert settings.block_size == 47
    assert GameLayout(settings).window_size == (870, 718)


@pytest.mark.parametrize("height, shown", [(700, False), (699, True)])
def test_screen_warning(monkeypatch, tmp_path, height, shown):
    app = App(tmp_path, "test")
    used = []
    monkeypatch.setattr(App, "screen_size", lambda self: (1366, height))
    monkeypatch.setattr(SettingsView, "_draw_warning", lambda *args: used.append(True))
    monkeypatch.setattr(pygame.event, "get", lambda: [pygame.event.Event(pygame.QUIT)])
    app.run()
    assert used == [True] * shown
