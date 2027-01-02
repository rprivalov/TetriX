"""Правила: очки, уровни и скорость падения."""


class GameRules:
    def __init__(self, settings):
        self.settings = settings

    def line_score(self, cleared: int) -> int:
        """Очки за ряды, очищенные одной фигурой."""
        if not 1 <= cleared <= len(self.settings.line_scores):
            return 0
        return self.settings.line_scores[cleared - 1]

    def hard_drop_score(self, cells: int) -> int:
        return max(cells, 0) * self.settings.hard_drop_points

    def level(self, lines: int) -> int:
        return self.settings.start_level + lines // self.settings.rows_per_level

    def rows_to_next_level(self, lines: int) -> int:
        """Сколько рядов осталось очистить до следующего уровня."""
        per_level = self.settings.rows_per_level
        return per_level - lines % per_level

    def fall_speed(self, level: int) -> float:
        """Секунд на одну клетку."""
        speed = self.settings.fall_speed - (level - 1) * self.settings.level_speed_step
        return max(speed, self.settings.min_fall_speed)
