"""Поле: зафиксированные клетки, столкновения и очистка рядов."""


class Board:
    EMPTY = (0, 0, 0)

    def __init__(self, columns: int, rows: int):
        self.columns = columns
        self.rows = rows
        self.locked = {}  # (x, y): цвет; y < 0 — выше поля

    @property
    def lost(self) -> bool:
        """Есть ли зафиксированные клетки в верхнем ряду или выше него."""
        return any(y < 1 for _x, y in self.locked)

    def fits(self, piece) -> bool:
        """Клетка выше поля допустима всегда, на поле — только свободная."""
        return all(y < 0 or (0 <= x < self.columns and y < self.rows
                             and (x, y) not in self.locked)
                   for x, y in piece.cells())

    def lock(self, piece) -> None:
        for cell in piece.cells():
            self.locked[cell] = piece.color

    def grid(self, piece) -> list:
        """Цвета клеток по рядам вместе с падающей фигурой."""
        grid = [[self.EMPTY] * self.columns for _ in range(self.rows)]
        for (x, y), color in self.locked.items():
            if 0 <= x < self.columns and 0 <= y < self.rows:
                grid[y][x] = color
        for x, y in piece.cells():
            if y >= 0:
                grid[y][x] = piece.color
        return grid

    def clear_rows(self) -> int:
        """Убирает заполненные ряды и возвращает их число."""
        full = [y for y in range(self.rows)
                if all((x, y) in self.locked for x in range(self.columns))]
        if full:
            # клетка опускается на число очищенных рядов под ней:
            # при full = [17, 19] ряд 15 опускается на 2, ряд 18 — на 1
            self.locked = {
                (x, y + sum(row > y for row in full)): color
                for (x, y), color in self.locked.items() if y not in full
            }
        return len(full)
