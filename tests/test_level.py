import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from tetrix import calculate_fall_speed, calculate_level, get_default_config


@pytest.fixture
def config():
    return get_default_config()


@pytest.mark.parametrize("total_cleared, expected", [
    (0, 1),
    (9, 2),
    (10, 3),
    (19, 4),
    (20, 5),
    (99, 20),
])
def test_calculate_level(total_cleared, expected, config):
    assert calculate_level(total_cleared, config) == expected


@pytest.mark.parametrize("level, expected", [
    (1, 0.45),
    (2, 0.40),
    (8, 0.10),
    (9, 0.05),
    (10, 0.05),
    (20, 0.05),
])
def test_calculate_fall_speed(level, expected, config):
    assert calculate_fall_speed(level, config) == pytest.approx(expected)
