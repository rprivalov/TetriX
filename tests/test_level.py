import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from tetrix import calculate_fall_speed, calculate_level


@pytest.mark.parametrize("total_cleared, expected", [
    (0, 1),
    (9, 2),
    (10, 2),
    (19, 4),
    (20, 4),
    (99, 20),
])
def test_calculate_level(total_cleared, expected):
    assert calculate_level(total_cleared) == expected


@pytest.mark.parametrize("level, expected", [
    (1, 0.47),
    (2, 0.44),
    (14, 0.08),
    (15, 0.05),
    (16, 0.05),
    (20, 0.05),
])
def test_calculate_fall_speed(level, expected):
    assert calculate_fall_speed(level) == pytest.approx(expected)
