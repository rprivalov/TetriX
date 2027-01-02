import pytest

from model.game_rules import GameRules
from model.settings import Settings


@pytest.fixture
def rules():
    return GameRules(Settings())


@pytest.mark.parametrize("rows, expected", [
    (0, 0), (1, 100), (2, 300), (3, 500), (4, 800),
])
def test_line_clear_score(rows, expected, rules):
    assert rules.line_score(rows) == expected


def test_hard_drop_score(rules):
    assert rules.hard_drop_score(10) == 20


def test_hard_drop_zero_or_negative(rules):
    assert rules.hard_drop_score(0) == 0
    assert rules.hard_drop_score(-1) == 0
