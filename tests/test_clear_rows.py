from tetrix import clear_rows, create_grid


def test_clear_non_adjacent_rows():
    locked = {}
    for x in range(10):
        locked[(x, 17)] = (1, 1, 1)
        locked[(x, 19)] = (1, 1, 1)
    locked[(0, 18)] = (9, 9, 9)

    grid = create_grid(locked)
    assert clear_rows(grid, locked) == 2
    assert locked == {(0, 19): (9, 9, 9)}