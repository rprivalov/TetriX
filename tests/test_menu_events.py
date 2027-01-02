"""Поведение меню настроек, которое сохраняет рефакторинг (issue #33)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller.app import App
from model.settings_store import SettingsStore

SPACE, ENTER, KP_ENTER = pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER
LEFT, RIGHT, UP, DOWN = pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN
QUIT = pygame.event.Event(pygame.QUIT)


class MenuRun:
    """Проводит меню по кадрам; партия заменена записью её настроек."""

    def __init__(self, monkeypatch, folder, frames):
        self.games, self.languages = [], []
        self.frames_read = 0
        self._events = iter(frames)
        save = SettingsStore.save

        def record_save(store, settings):
            self.languages.append(settings.language)
            save(store, settings)

        monkeypatch.setattr(SettingsStore, "save", record_save)
        monkeypatch.setattr(pygame.event, "get", self._next_events)
        self.app = App(folder, "test")
        self.app.play = self._game
        self.app.run()
        self.settings = self.app.store.load()

    def _game(self):
        self.games.append(self.app.settings.to_dict())
        return True

    def _next_events(self):
        self.frames_read += 1
        frame = next(self._events, [QUIT])
        if callable(frame):  # событиям мыши нужна уже нарисованная кнопка
            frame = frame(self.app.settings_view)
        return [pygame.event.Event(pygame.KEYDOWN, key=event, mod=0)
                if isinstance(event, int) else event for event in frame]


@pytest.fixture
def menu(monkeypatch, tmp_path):
    return lambda *frames: MenuRun(monkeypatch, tmp_path, frames)


def click(button):
    """Щелчок по кнопке запуска."""
    return lambda view: [pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=button, pos=view.hitboxes[-1][0].center)]


def test_space_on_number_does_nothing(menu):
    run = menu([DOWN, SPACE])
    assert run.settings.block_size == 30
    assert run.games == []


@pytest.mark.parametrize("key", [SPACE, LEFT, RIGHT])
def test_grid_is_toggled(menu, key):
    assert menu([DOWN] * 5 + [key]).settings.show_grid is False


def test_language_is_saved_on_each_change(menu):
    run = menu([DOWN] * 6 + [RIGHT, RIGHT])
    assert run.languages == ["ru", "fr", "fr"]  # последняя запись при выходе


@pytest.mark.parametrize("keys", [[UP, SPACE], [KP_ENTER], [ENTER]])
def test_keys_start_game(menu, keys):
    assert len(menu(keys).games) == 1


@pytest.mark.parametrize("button, games", [(1, 1), (3, 0)])
def test_only_left_button_starts_game(menu, button, games):
    assert len(menu(click(button)).games) == games


def test_events_after_start_are_dropped(menu):
    run = menu([ENTER, DOWN, RIGHT])
    assert len(run.games) == 1
    assert run.settings.block_size == 30


def test_start_after_quit_returns_to_menu(menu):
    run = menu([QUIT, ENTER])
    assert len(run.games) == 1
    assert run.frames_read == 2  # меню продолжило работу


def test_change_after_quit_is_saved(menu):
    run = menu([QUIT, DOWN, RIGHT])
    assert run.frames_read == 1
    assert run.settings.block_size == 35
