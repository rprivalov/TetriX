"""Приложение: пути к данным, точка входа и импорт модулей (issue #33)."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from controller.app import App

ROOT = Path(__file__).resolve().parent.parent

CHECK_IMPORT = """
import importlib, pkgutil
import model, view, controller, tetrix
for package in (model, view, controller):
    for item in pkgutil.iter_modules(package.__path__):
        importlib.import_module(f"{package.__name__}.{item.name}")
import pygame
print(pygame.display.get_init(), pygame.font.get_init())
"""

# запуск tetrix.py, в котором окно сразу закрывают
CHECK_RUN = """
import runpy, sys
import pygame
pygame.event.get = lambda: [pygame.event.Event(pygame.QUIT)]
sys.path.insert(0, sys.argv[1])
runpy.run_path(sys.argv[1] + "/tetrix.py", run_name="__main__")
"""


def run_python(code, *args, cwd):
    return subprocess.run([sys.executable, "-B", "-c", code, *args], cwd=cwd,
                          capture_output=True, text=True, check=True).stdout


def test_data_files_are_in_base_dir(tmp_path):
    app = App(tmp_path, "test")
    assert app.store.path == tmp_path / "tetrix_config.json"
    assert app.highscores.path == tmp_path / "tetrix_highscore.json"


def test_import_does_not_start_pygame():
    assert run_python(CHECK_IMPORT, cwd=ROOT).splitlines()[-1] == "False False"


def test_data_path_does_not_depend_on_current_dir(tmp_path):
    program, other = tmp_path / "program", tmp_path / "other"
    program.mkdir()
    other.mkdir()
    for name in ("tetrix.py", "tetrix_i18n.json"):
        shutil.copy(ROOT / name, program)
    for name in ("model", "view", "controller"):
        shutil.copytree(ROOT / name, program / name,
                        ignore=shutil.ignore_patterns("__pycache__"))
    run_python(CHECK_RUN, str(program), cwd=other)
    assert (program / "tetrix_config.json").exists()
    assert list(other.iterdir()) == []
