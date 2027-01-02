"""Размеры и расположение окна игры, поля и панели."""


class GameLayout:
    PANEL_SLOTS = 10        # места 1..10 для текста
    NEXT_SHAPE_SLOT = 11    # место под следующую фигуру
    PANEL_SLOT_STEP = 37    # шаг между местами, px
    PREVIEW_CELLS = 4       # сторона области следующей фигуры, клеток
    MIN_FIELD_WIDTH = 300   # место под поле: окно не уже 700
    MIN_HEIGHT = 650
    PANEL_FIXED_HEIGHT = 530  # высота панели без следующей фигуры

    def __init__(self, settings):
        block = settings.block_size
        self.block_size = block
        self.field_width = settings.board_width * block
        self.field_height = settings.board_height * block
        self.field_place = max(self.field_width, self.MIN_FIELD_WIDTH)
        self.width = self.field_place + 400
        self.height = max(self.field_height + 50, self.MIN_HEIGHT,
                          self.PANEL_FIXED_HEIGHT + self.PREVIEW_CELLS * block)
        self.field_x = 50 + (self.field_place - self.field_width) // 2
        self.field_y = (self.height - self.field_height) // 2
        self.title_position = (self.field_place + 100, 10)  # правее места под поле
        self.panel_position = (self.field_place + 110, 110)

    @property
    def window_size(self) -> tuple:
        return (self.width, self.height)

    @property
    def field_rect(self) -> tuple:
        return (self.field_x, self.field_y, self.field_width, self.field_height)

    @property
    def overlay_width(self) -> int:
        """Ширина надписи по центру поля, при которой она не выходит за окно."""
        return self.field_place + 90

    def overlay_position(self, size: tuple) -> tuple:
        """Место надписи по центру поля, не левее края окна."""
        x, y = self._center(size, self.field_rect)
        return (max(x, 0), y)

    def preview_area(self, x: int, y: int, label_width: int) -> tuple:
        """Область следующей фигуры (x, y, w, h) по центру под надписью."""
        side = self.PREVIEW_CELLS * self.block_size
        return (x + (label_width - side) // 2, y, side, side)

    def shape_offset(self, form: list, area: tuple) -> tuple:
        """Начало сетки фигуры, при котором занятые клетки стоят по центру area."""
        block = self.block_size
        cells = [(j, i) for i, line in enumerate(form)
                 for j, cell in enumerate(line) if cell == '0']
        columns = [j for j, _ in cells]
        rows = [i for _, i in cells]
        size = ((max(columns) - min(columns) + 1) * block,
                (max(rows) - min(rows) + 1) * block)
        x, y = self._center(size, area)
        return (x - min(columns) * block, y - min(rows) * block)

    @staticmethod
    def _center(size: tuple, rect: tuple) -> tuple:
        """Левый верхний угол объекта size, отцентрированного в rect."""
        width, height = size
        x, y, rect_width, rect_height = rect
        return (x + (rect_width - width) // 2, y + (rect_height - height) // 2)
