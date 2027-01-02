from model.board import Board


def test_clear_non_adjacent_rows():
    board = Board(10, 20)
    for x in range(10):
        board.locked[(x, 17)] = (1, 1, 1)
        board.locked[(x, 19)] = (1, 1, 1)
    board.locked[(0, 18)] = (9, 9, 9)

    assert board.clear_rows() == 2
    assert board.locked == {(0, 19): (9, 9, 9)}
