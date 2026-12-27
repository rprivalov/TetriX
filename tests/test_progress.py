"""Тесты прогресса до следующего уровня (issue #28)."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

import tetrix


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
    config = {"rows_per_level": per_level}
    assert tetrix.rows_to_next_level(total, config) == left


@pytest.mark.parametrize("total", range(12))
def test_rows_to_next_level_matches_level(total):
    config = tetrix.get_default_config()
    left = tetrix.rows_to_next_level(total, config)
    level = tetrix.calculate_level(total, config)
    assert tetrix.calculate_level(total + left - 1, config) == level
    assert tetrix.calculate_level(total + left, config) == level + 1


def test_to_next_level_text():
    assert tetrix.tr("to_next_level") == "To next level"
