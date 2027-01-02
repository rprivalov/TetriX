"""Что помещается на экран."""
from model.game_layout import GameLayout
from model.settings import Settings


class ScreenLimits:
    MARGIN = 50

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height

    def max_block_size(self, columns: int, rows: int) -> int:
        """Наибольший блок, при котором поле помещается на экран."""
        block = min((self.width - 400 - self.MARGIN) // columns,
                    (self.height - 50 - self.MARGIN) // rows)
        return max(block, Settings.RANGES["block_size"][1])

    def fitted_block_size(self, settings: Settings) -> int:
        """Размер блока, уменьшенный, если окно не помещается на экран."""
        layout = GameLayout(settings)
        if layout.width <= self.width - self.MARGIN and layout.height <= self.height:
            return settings.block_size
        block = self.max_block_size(settings.board_width, settings.board_height)
        # при крупных блоках высоту окна задаёт следующая фигура на панели
        panel_block = ((self.height - self.MARGIN - GameLayout.PANEL_FIXED_HEIGHT)
                       // GameLayout.PREVIEW_CELLS)
        return min(settings.block_size, block, max(panel_block, Settings.block_size))

    def too_big(self, layout: GameLayout) -> bool:
        """Нужно ли предупредить, что окно может не поместиться."""
        return (layout.width > self.width - self.MARGIN
                or layout.height > self.height - self.MARGIN)
