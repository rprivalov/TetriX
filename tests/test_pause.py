import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from tetrix import toggle_paused, advance_fall_time


# ============================================================
# toggle_paused
# ============================================================

def test_toggle_paused_false_becomes_true():
    """toggle_paused(False) == True"""
    assert toggle_paused(False) is True


def test_toggle_paused_true_becomes_false():
    """toggle_paused(True) == False"""
    assert toggle_paused(True) is False


def test_toggle_paused_double_call():
    """toggle_paused(toggle_paused(False)) == False (двойной вызов возвращает исходное)"""
    assert toggle_paused(toggle_paused(False)) is False


# ============================================================
# advance_fall_time(paused, fall_time, delta_ms)
# ============================================================

def test_advance_fall_time_paused():
    """advance_fall_time(True, 100.0, 50.0) == 0.0 (пауза)"""
    assert advance_fall_time(True, 100.0, 50.0) == pytest.approx(0.0)


def test_advance_fall_time_not_paused():
    """advance_fall_time(False, 100.0, 50.0) == 150.0 (без паузы)"""
    assert advance_fall_time(False, 100.0, 50.0) == pytest.approx(150.0)


def test_advance_fall_time_zero_delta():
    """advance_fall_time(False, 0.0, 0.0) == 0.0 (delta_ms = 0)"""
    assert advance_fall_time(False, 0.0, 0.0) == pytest.approx(0.0)


def test_advance_fall_time_paused_zero_delta():
    """advance_fall_time(True, 100.0, 0.0) == 0.0 (пауза, delta 0)"""
    assert advance_fall_time(True, 100.0, 0.0) == pytest.approx(0.0)
