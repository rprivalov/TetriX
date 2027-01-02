"""Игровой экран. Только читает партию."""
import pygame

from model.slot_cursor import SlotCursor


class GameView:
    BACKGROUND = (0, 0, 0)
    GRID_COLOR = (128, 128, 128)
    BORDER_COLOR = (255, 0, 0)
    LABEL_COLOR = (255, 255, 255)
    VALUE_COLOR = (255, 255, 0)
    OVERLAY_COLOR = (255, 255, 255)

    def __init__(self, text, layout, show_grid: bool):
        self.text = text
        self.layout = layout
        self.show_grid = show_grid
        self.slots = SlotCursor(layout.panel_position, layout.PANEL_SLOT_STEP,
                                layout.PANEL_SLOTS, (layout.NEXT_SHAPE_SLOT,))

    def draw(self, surface, game, high_score: int) -> None:
        self.slots.reset()  # новый кадр: места снова с первого
        surface.fill(self.BACKGROUND)
        self.text.draw_title(surface, self.layout.title_position)
        self._draw_field(surface, game.frame_grid)
        self._draw_next(surface, game.next)
        self._draw_score(surface, game, high_score)
        if game.paused:
            self._draw_pause(surface)

    def draw_game_over(self, surface, score: int, new_record: bool) -> None:
        """Надписи конца игры поверх последнего кадра."""
        bottom = self._draw_middle(surface, self.text.tr("game_over"), 60)
        bottom = self._draw_middle(surface, f"{self.text.tr('your_score')}: {score}",
                                   40, bottom)
        if new_record:
            self._draw_middle(surface, self.text.tr("new_record"), 40, bottom)

    def _draw_field(self, surface, grid: list) -> None:
        x, y, _width, _height = self.layout.field_rect
        block = self.layout.block_size
        for i, row in enumerate(grid):
            for j, color in enumerate(row):
                pygame.draw.rect(surface, color,
                                 (x + j * block, y + i * block, block, block), 0)
        if self.show_grid:
            self._draw_grid(surface, len(grid), len(grid[0]))
        pygame.draw.rect(surface, self.BORDER_COLOR, self.layout.field_rect, 5)

    def _draw_grid(self, surface, rows: int, columns: int) -> None:
        x, y, width, height = self.layout.field_rect
        block = self.layout.block_size
        for i in range(rows):
            pygame.draw.line(surface, self.GRID_COLOR,
                             (x, y + i * block), (x + width, y + i * block))
        for j in range(columns):
            pygame.draw.line(surface, self.GRID_COLOR,
                             (x + j * block, y), (x + j * block, y + height))

    def _draw_next(self, surface, piece) -> None:
        """Следующая фигура по центру под своей надписью."""
        text, font = self.text.tr("next_shape"), self.text.place("next_shape")
        x, y = self.text.draw_slot(surface, text, font, self.slots, self.LABEL_COLOR,
                                   slot=self.layout.NEXT_SHAPE_SLOT)
        block = self.layout.block_size
        area = self.layout.preview_area(x, y, font.size(text)[0])
        x, y = self.layout.shape_offset(piece.form, area)
        for i, line in enumerate(piece.form):
            for j, cell in enumerate(line):
                if cell == '0':
                    pygame.draw.rect(surface, piece.color,
                                     (x + j * block, y + i * block, block, block), 0)

    def _draw_score(self, surface, game, high_score: int) -> None:
        font = self.text.font(30, bold=True, italic=True)
        for key, value in (
                ("high_score", max(high_score, game.score)),
                ("your_score", game.score),
                ("level", game.frame_level),
                ("lines", game.lines),
                ("to_next_level", game.rows_to_next_level)):
            self.text.draw_slot(surface, self.text.tr(key), self.text.place(key),
                                self.slots, self.LABEL_COLOR)
            self.text.draw_slot(surface, str(value), font, self.slots, self.VALUE_COLOR)

    def _draw_pause(self, surface) -> None:
        text = self.text.tr("paused")
        label = self._overlay_label(text, 60)
        surface.blit(label, self.layout.overlay_position(label.get_size()))

    def _draw_middle(self, surface, text: str, size: int, y=None) -> float:
        """Надпись по центру поля; без y — по центру окна. Возвращает её низ."""
        label = self._overlay_label(text, size)
        if y is None:
            y = self.layout.height / 2 - label.get_height() / 2
        surface.blit(label, (self.layout.overlay_position(label.get_size())[0], y))
        return y + label.get_height()

    def _overlay_label(self, text: str, size: int):
        font = self.text.fit(text, size, self.layout.overlay_width, bold=True)
        return font.render(text, 1, self.OVERLAY_COLOR)
