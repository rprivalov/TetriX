"""Настройки игры: значения, проверка и изменение."""
from dataclasses import asdict, dataclass, field, fields
from typing import ClassVar

from model.difficulty import Difficulty


@dataclass
class Settings:
    """Порядок полей задаёт порядок ключей в файле настроек."""

    LANGUAGES: ClassVar[tuple] = ("en", "ru", "fr", "de", "es", "it")
    LINE_SCORES_COUNT: ClassVar[int] = 4  # очки за 1, 2, 3 и 4 ряда сразу
    RANGES: ClassVar[dict] = {  # имя: (тип, минимум, максимум)
        "block_size": (int, 15, 60),
        "board_width": (int, 5, 30),
        "board_height": (int, 10, 40),
        "start_level": (int, 1, 9),
        "fall_speed": (float, 0.10, 1.00),
        "level_speed_step": (float, 0.01, 0.10),
        "min_fall_speed": (float, 0.01, 0.10),
        "rows_per_level": (int, 3, 15),
        "hard_drop_points": (int, 1, 10),
    }
    STEPS: ClassVar[dict] = {"block_size": 5, "board_width": 1, "board_height": 1,
                             "start_level": 1}
    FAST_FACTOR: ClassVar[int] = 10  # шаг с Shift

    difficulty: Difficulty = Difficulty.BEGINNER
    block_size: int = 30
    board_width: int = 10
    board_height: int = 20
    start_level: int = 1
    show_grid: bool = True
    language: str = "en"
    fall_speed: float = 0.45
    level_speed_step: float = 0.05
    min_fall_speed: float = 0.05
    rows_per_level: int = 5
    hard_drop_points: int = 2
    line_scores: list = field(default_factory=lambda: [100, 300, 500, 800])

    @classmethod
    def from_dict(cls, data) -> "Settings":
        """Неверное значение заменяется значением по умолчанию.

        Без верной сложности (например, в файле версии 2.0) она считается
        своей, чтобы размеры поля из файла сохранились.
        """
        settings = cls()
        if isinstance(data, dict):
            settings.difficulty = Difficulty.CUSTOM
            for item in fields(cls):
                if item.name in data:
                    settings._load_value(item.name, data[item.name])
            if settings.difficulty != Difficulty.CUSTOM:
                settings.set_difficulty(settings.difficulty)  # важнее значений из файла
        return settings

    def to_dict(self) -> dict:
        return {**asdict(self), "difficulty": self.difficulty.value}

    def set_difficulty(self, difficulty: Difficulty) -> None:
        """Выбирает уровень и сразу задаёт его параметры."""
        self.difficulty = difficulty
        for name, value in difficulty.preset.items():
            setattr(self, name, value)

    def locked(self, name: str) -> bool:
        """Параметр задан уровнем сложности и вручную не меняется."""
        return self.difficulty != Difficulty.CUSTOM and name in self.difficulty.preset

    def toggle(self, name: str) -> None:
        """Переключает параметр «да/нет»."""
        setattr(self, name, not getattr(self, name))

    def change(self, name: str, direction: int, fast: bool = False) -> None:
        """Меняет параметр на шаг (direction: -1 или 1), число при fast — на десять."""
        if self.locked(name):
            return
        if name == "difficulty":
            self.set_difficulty(self._next(tuple(Difficulty), self.difficulty, direction))
        elif name == "language":
            self.language = self._next(self.LANGUAGES, self.language, direction)
        elif name in self.STEPS:
            _type, low, high = self.RANGES[name]
            step = self.STEPS[name] * (self.FAST_FACTOR if fast else 1)
            value = getattr(self, name) + direction * step
            setattr(self, name, max(low, min(value, high)))
        elif name == "show_grid":
            self.toggle(name)

    def fit_to(self, limits) -> None:
        """Уменьшает блок, если окно игры не помещается на экран."""
        self.block_size = limits.fitted_block_size(self)

    def _load_value(self, name: str, value) -> None:
        """Записывает значение из файла, если оно верное."""
        if name == "difficulty":
            valid = value in [item.value for item in Difficulty]
            value = Difficulty(value) if valid else None
        elif name == "language":
            valid = isinstance(value, str) and value in self.LANGUAGES
        elif name == "show_grid":
            valid = isinstance(value, bool)
        elif name == "line_scores":
            valid = (isinstance(value, list) and len(value) == self.LINE_SCORES_COUNT
                     and all(type(score) is int and score > 0 for score in value))
        else:
            kind, low, high = self.RANGES[name]
            valid = type(value) is int or (kind is float and type(value) is float)
            if valid:
                value = kind(value)
                valid = low <= value <= high  # NaN и бесконечность не проходят
        if valid:
            setattr(self, name, list(value) if name == "line_scores" else value)

    @staticmethod
    def _next(values: tuple, current, direction: int):
        """Соседнее значение по кругу."""
        return values[(values.index(current) + direction) % len(values)]
