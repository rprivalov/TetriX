#!/usr/bin/env python3
"""TetriX на pygame: точка входа."""
from pathlib import Path

from controller.app import App

VERSION = "2.0"  # <major>.<minor>, совпадает с тегом v<VERSION>


if __name__ == '__main__':
    App(Path(__file__).resolve().parent, f"TetriX {VERSION}").run()
