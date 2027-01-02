"""Партия, поле и фигура без pygame (issue #33)."""
import random

import pytest

from model.board import Board
from model.game import Game
from model.piece import Piece
from model.settings import Settings


@pytest.mark.parametrize("shape", Piece.SHAPES)
def test_new_piece_is_above_field(shape):
    piece = Piece(5, 0, shape)
    assert len(piece.cells()) == 4
    assert all(y < 0 for _x, y in piece.cells())


@pytest.mark.parametrize("shape", Piece.SHAPES)
def test_full_turn_returns_piece(shape):
    piece = Piece(5, 0, shape)
    cells = piece.cells()
    for _ in shape:
        piece.turn(1)
    assert piece.cells() == cells


@pytest.mark.parametrize("column, row, expected", [
    (1, 4, True), (0, 4, False),     # левый край
    (9, 4, True), (10, 4, False),    # правый край
    (5, 20, True), (5, 21, False),   # дно
])
def test_board_edges(column, row, expected):
    assert Board(10, 20).fits(Piece(column, row, Piece.O)) is expected


def test_piece_does_not_fit_locked_cell():
    board = Board(10, 20)
    board.locked[(5, 19)] = (1, 1, 1)
    assert not board.fits(Piece(5, 20, Piece.O))
    assert board.fits(Piece(5, 19, Piece.O))


def test_pieces_come_in_random_order_of_rng():
    game = Game(Settings(), random.Random(7))
    rng = random.Random(7)
    expected = [rng.choice(Piece.SHAPES) for _ in range(6)]
    shapes = [game.current.shape]
    for _ in range(4):
        shapes.append(game.next.shape)
        game.begin_frame(0)
        game.hard_drop()
        game.end_frame()
        assert game.current.shape == shapes[-1]
    assert shapes == expected[:5]


def test_new_game_starts_clean():
    settings = Settings()
    first = Game(settings, random.Random(1))
    for _ in range(3):
        first.begin_frame(0)
        first.hard_drop()
        first.end_frame()
    first.toggle_pause()
    second = Game(settings, random.Random(1))
    assert (second.score, second.lines, second.paused, second.over) == (0, 0, False, False)
    assert second.board.locked == {}
    assert first.score > 0
