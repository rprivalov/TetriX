"""Уровни сложности."""
from enum import Enum


class Difficulty(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"
    CUSTOM = "custom"

    @property
    def preset(self) -> dict:
        """Параметры, которые задаёт уровень. Для CUSTOM это начальные значения."""
        width, height, start_level = {
            Difficulty.BEGINNER: (10, 20, 1),
            Difficulty.INTERMEDIATE: (15, 25, 3),
            Difficulty.EXPERT: (20, 30, 5),
            Difficulty.CUSTOM: (10, 20, 1),
        }[self]
        return {"board_width": width, "board_height": height, "start_level": start_level}
