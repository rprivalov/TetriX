import pytest

from model.game_rules import GameRules
from model.settings import Settings


@pytest.fixture
def rules():
    return GameRules(Settings())


@pytest.mark.parametrize("total_cleared, expected", [
    (0, 1),
    (9, 2),
    (10, 3),
    (19, 4),
    (20, 5),
    (99, 20),
])
def test_calculate_level(total_cleared, expected, rules):
    assert rules.level(total_cleared) == expected


@pytest.mark.parametrize("level, expected", [
    (1, 0.45),
    (2, 0.40),
    (8, 0.10),
    (9, 0.05),
    (10, 0.05),
    (20, 0.05),
])
def test_calculate_fall_speed(level, expected, rules):
    assert rules.fall_speed(level) == pytest.approx(expected)
