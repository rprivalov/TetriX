"""Рекорд в JSON."""
import json
from pathlib import Path


class HighscoreStore:
    KEY = "high_score"

    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> int:
        """Рекорд из файла. При отсутствии или повреждении файла — 0."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return 0
        value = data.get(self.KEY) if isinstance(data, dict) else None
        return value if type(value) is int and value > 0 else 0

    def save(self, score: int) -> None:
        """Записывает счёт, только если он выше рекорда."""
        if score <= self.load():
            return
        try:
            self.path.write_text(json.dumps({self.KEY: score}), encoding="utf-8")
        except OSError:
            pass
