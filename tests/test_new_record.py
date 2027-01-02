"""Надпись «Новый рекорд!» на экране Game Over (issue #43)."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from controller import app as app_module
from controller.app import App
from controller.game_over_controller import GameOverController
from model.board import Board
from model.game import Game
from model.game_layout import GameLayout
from model.settings import Settings
from model.translator import Translator
from view.game_view import GameView
from view.text_painter import TextPainter

I18N_PATH = Path(__file__).resolve().parent.parent / "tetrix_i18n.json"


@pytest.fixture
def play(monkeypatch, tmp_path):
    """Проводит партию с готовым счётом и возвращает приложение и надписи конца игры."""
    shown = []
    monkeypatch.setattr(GameView, "_draw_middle",
                        lambda view, surface, text, *args: shown.append(text))
    monkeypatch.setattr(GameOverController, "wait", lambda controller: True)

    def run(score, record=0, lost=True):
        def new_game(settings, rng):
            game = Game(settings, rng)
            game.score = score
            return game

        monkeypatch.setattr(app_module, "Game", new_game)
        monkeypatch.setattr(Board, "lost", property(lambda board: lost))
        pygame.init()
        app = App(tmp_path, "test")
        app.highscores.save(record)
        app.prepare()
        assert app.play() is True
        pygame.quit()
        return app, shown

    return run


@pytest.mark.parametrize("score, record, expected", [
    (10, 0, True),
    (101, 100, True),
    (100, 100, False),
    (99, 100, False),
    (0, 0, False),
])
def test_text_is_shown_only_for_new_record(play, score, record, expected):
    app, shown = play(score, record)
    texts = ["Game Over!", f"Your Score: {score}"]
    assert shown == texts + ["New record!"] * expected
    assert app.highscores.load() == max(score, record)


def test_escape_saves_record_without_text(play, monkeypatch):
    escape = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
    monkeypatch.setattr(pygame.event, "get", lambda: [escape])
    app, shown = play(50, lost=False)
    assert shown == []
    assert app.highscores.load() == 50


def test_record_that_cannot_be_saved(play, tmp_path):
    (tmp_path / "tetrix_highscore.json").mkdir()
    app, shown = play(50)
    assert shown[-1] == "New record!"
    assert app.highscores.load() == 0


@pytest.mark.parametrize("code", Settings.LANGUAGES)
@pytest.mark.parametrize("width, height, block", [(5, 10, 15), (10, 20, 30)])
def test_texts_are_inside_window(monkeypatch, code, width, height, block):
    pygame.font.init()
    translator = Translator(I18N_PATH)
    translator.set_language(code)
    layout = GameLayout(Settings(board_width=width, board_height=height, block_size=block))
    areas = []

    class Surface(pygame.Surface):
        def blit(self, image, position):
            areas.append(pygame.Rect(position, image.get_size()))

    GameView(TextPainter(translator), layout, True).draw_game_over(
        Surface(layout.window_size), 999999, True)
    assert len(areas) == 3
    window = pygame.Rect((0, 0), layout.window_size)
    assert all(window.contains(area) for area in areas)
    assert all(upper.bottom <= lower.top for upper, lower in zip(areas, areas[1:]))
