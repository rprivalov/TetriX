import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from tetrix import hard_drop_score, line_clear_score, get_default_config


@pytest.fixture
def config():
    return get_default_config()


@pytest.mark.parametrize("rows, expected", [
    (0, 0), (1, 100), (2, 300), (3, 500), (4, 800),
])
def test_line_clear_score(rows, expected, config):
    assert line_clear_score(rows, config) == expected


def test_hard_drop_score(config):
    assert hard_drop_score(10, config) == 20


def test_hard_drop_zero_or_negative(config):
    assert hard_drop_score(0, config) == 0
    assert hard_drop_score(-1, config) == 0
