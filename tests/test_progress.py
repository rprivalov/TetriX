"""Тесты прогресса до следующего уровня (issue #28)."""
import pytest

from model.game_rules import GameRules
from model.settings import Settings
from model.translator import Translator


@pytest.mark.parametrize("per_level, total, left", [
    (5, 0, 5),
    (5, 1, 4),
    (5, 4, 1),
    (5, 5, 5),
    (5, 7, 3),
    (3, 2, 1),
    (3, 3, 3),
])
def test_rows_to_next_level(per_level, total, left):
    rules = GameRules(Settings(rows_per_level=per_level))
    assert rules.rows_to_next_level(total) == left


@pytest.mark.parametrize("total", range(12))
def test_rows_to_next_level_matches_level(total):
    rules = GameRules(Settings())
    left = rules.rows_to_next_level(total)
    level = rules.level(total)
    assert rules.level(total + left - 1) == level
    assert rules.level(total + left) == level + 1


def test_to_next_level_text(tmp_path):
    assert Translator(tmp_path / "no.json").tr("to_next_level") == "To next level"
