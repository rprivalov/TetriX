"""Отрисовка без лишней работы: шрифты из кэша, каждая линия сетки один раз."""
import random

import pygame
import pytest

from model.game import Game
from model.game_layout import GameLayout
from model.settings import Settings
from model.translator import Translator
from view.game_view import GameView
from view.text_painter import TextPainter


@pytest.fixture
def painter(tmp_path):
    pygame.font.init()
    return TextPainter(Translator(tmp_path / "нет.json"))


def test_font_is_created_once_per_style(painter):
    font = painter.font(30, bold=True)
    assert painter.font(30, bold=True) is font
    assert painter.font(30) is not font
    assert painter.font(30, italic=True) is not painter.font(30)
    assert painter.font(31, bold=True) is not font


def test_next_frame_creates_no_fonts(painter, monkeypatch):
    settings = Settings()
    layout = GameLayout(settings)
    view = GameView(painter, layout, True)
    game = Game(settings, random.Random(1))
    surface = pygame.Surface(layout.window_size)
    game.begin_frame(0)
    game.end_frame()
    view.draw(surface, game, 0)

    def forbidden(*_args, **_kwargs):
        raise AssertionError("шрифт создан повторно")

    monkeypatch.setattr(pygame.font, "SysFont", forbidden)
    view.draw(surface, game, 0)


def test_each_grid_line_is_drawn_once(painter, monkeypatch):
    settings = Settings()
    view = GameView(painter, GameLayout(settings), True)
    lines = []
    monkeypatch.setattr(pygame.draw, "line",
                        lambda _surface, _color, start, end: lines.append((start, end)))
    view._draw_grid(None, settings.board_height, settings.board_width)
    assert len(lines) == len(set(lines)) == settings.board_height + settings.board_width
