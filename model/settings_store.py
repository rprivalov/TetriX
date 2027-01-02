"""Чтение и запись настроек в JSON."""
import json
from pathlib import Path

from model.settings import Settings


class SettingsStore:
    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> Settings:
        """При отсутствии или повреждении файла возвращает умолчания."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return Settings()
        return Settings.from_dict(data)

    def save(self, settings: Settings) -> None:
        """Ошибка записи не мешает игре."""
        text = json.dumps(settings.to_dict(), ensure_ascii=False, indent=2)
        try:
            self.path.write_text(text, encoding="utf-8")
        except OSError:
            pass
