"""Переводы надписей."""
import json
from pathlib import Path

from model.settings import Settings


class Translator:
    DEFAULT_LANGUAGE = "en"
    BUILTIN = {  # английский на случай, если файла или надписи в нём нет
        "settings": "Settings",
        "difficulty": "Difficulty",
        "beginner": "Beginner",
        "intermediate": "Intermediate",
        "expert": "Expert",
        "custom": "Custom",
        "block_size": "Block Size",
        "board_width": "Board Width",
        "board_height": "Board Height",
        "start_level": "Start Level",
        "show_grid": "Show Grid",
        "language": "Language",
        "start_game": "Start Game",
        "on": "On",
        "off": "Off",
        "hint": "Up/Down select, Left/Right change, Shift x10, Enter start, Esc quit",
        "warning_screen": "Warning: window may not fit on screen",
        "high_score": "High Score",
        "your_score": "Your Score",
        "level": "Current Level",
        "lines": "Lines cleared",
        "to_next_level": "To next level",
        "next_shape": "Next Shape",
        "paused": "Paused",
        "game_over": "Game Over!",
        "new_record": "New record!",
    }

    def __init__(self, path):
        self.language = self.DEFAULT_LANGUAGE
        self.texts = self._load(path)

    def set_language(self, code) -> None:
        """Неизвестный код заменяется английским."""
        self.language = code if code in Settings.LANGUAGES else self.DEFAULT_LANGUAGE

    def tr(self, key: str) -> str:
        """Текст на выбранном языке, иначе английский, иначе сам ключ."""
        for code in (self.language, self.DEFAULT_LANGUAGE):
            if key in self.texts.get(code, {}):
                return self.texts[code][key]
        return self.BUILTIN.get(key, key)

    @staticmethod
    def _load(path) -> dict:
        """Негодный файл и негодные значения пропускаются."""
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return {}
        if not isinstance(data, dict):
            return {}
        return {
            code: {key: text for key, text in section.items()
                   if isinstance(text, str) and text.strip()}
            for code, section in data.items() if isinstance(section, dict)
        }
