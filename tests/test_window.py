"""Окна меню и игры открываются по центру экрана (issue #35)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from controller.app import App
from model.game_layout import GameLayout
from view.settings_view import SettingsView


def test_every_window_is_created_anew_and_centered(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEO_CENTERED", "")  # вернуть среду после теста
    monkeypatch.delenv("SDL_VIDEO_CENTERED")
    app = App(tmp_path, "test")
    opened, created = [], []
    set_mode, display_init = pygame.display.set_mode, pygame.display.init

    def spy_init():
        created.append(os.environ.get("SDL_VIDEO_CENTERED"))
        display_init()

    def spy_set_mode(size):
        opened.append((size, len(created)))
        return set_mode(size)

    def menu_loop():
        app.play()
        app._open_menu()
        assert pygame.display.get_caption()[0] == "test"

    monkeypatch.setattr(pygame.display, "init", spy_init)
    monkeypatch.setattr(pygame.display, "set_mode", spy_set_mode)
    monkeypatch.setattr(pygame.event, "get", lambda: [pygame.event.Event(pygame.QUIT)])
    monkeypatch.setattr(app, "_menu_loop", menu_loop)
    app.run()

    game = GameLayout(app.settings).window_size
    assert [size for size, _count in opened] == [SettingsView.SIZE, game, SettingsView.SIZE]
    assert len({count for _size, count in opened}) == 3  # перед каждым окном экран запущен заново
    assert set(created) == {"1"}
