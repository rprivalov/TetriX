"""Пакет model не зависит от pygame, view и controller (issue #33)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECK = """
import importlib, pkgutil, sys
import model
for item in pkgutil.iter_modules(model.__path__):
    importlib.import_module(f"model.{item.name}")
print([name for name in ("pygame", "view", "controller", "tetrix") if name in sys.modules])
"""


def test_model_does_not_import_pygame():
    result = subprocess.run([sys.executable, "-c", CHECK], cwd=ROOT,
                            capture_output=True, text=True, check=True)
    assert result.stdout.strip() == "[]"
