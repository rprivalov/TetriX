"""Надписи: шрифты, подгонка под ширину места, заголовок."""
import pygame


class TextPainter:
    FONT = "comicsans"
    TITLE = "TetriX"  # не переводится
    TITLE_COLOR = (255, 255, 255)
    MIN_SIZE = 12
    PANEL_WIDTH = 290    # от колонки панели до правого края окна
    OVERLAY_WIDTH = 390  # пауза и конец игры при поле по умолчанию
    # id: (кегль, bold, italic, ширина места, px)
    PLACES = {
        "settings": (40, True, False, 600),
        "difficulty": (24, False, False, 250),
        "beginner": (24, False, False, 180),
        "intermediate": (24, False, False, 180),
        "expert": (24, False, False, 180),
        "custom": (24, False, False, 180),
        "block_size": (24, False, False, 250),
        "board_width": (24, False, False, 250),
        "board_height": (24, False, False, 250),
        "start_level": (24, False, False, 250),
        "show_grid": (24, False, False, 250),
        "language": (24, False, False, 250),
        "on": (24, False, False, 180),
        "off": (24, False, False, 180),
        "start_game": (40, True, False, 280),
        "hint": (16, False, False, 620),
        "warning_screen": (16, False, False, 620),
        "high_score": (30, True, True, PANEL_WIDTH),
        "your_score": (30, True, True, PANEL_WIDTH),
        "level": (30, True, True, PANEL_WIDTH),
        "lines": (30, True, True, PANEL_WIDTH),
        "to_next_level": (30, True, True, PANEL_WIDTH),
        "next_shape": (30, True, True, PANEL_WIDTH),
        "paused": (60, True, False, OVERLAY_WIDTH),
        "game_over": (60, True, False, OVERLAY_WIDTH),
        "new_record": (40, True, False, OVERLAY_WIDTH),
    }

    def __init__(self, translator, font_name: str = FONT):
        self.translator = translator
        self.font_name = font_name
        self._sizes = {}  # подобранные кегли
        self._fonts = {}  # после pygame.quit() негодны, нужен новый объект

    def tr(self, key: str) -> str:
        return self.translator.tr(key)

    def font(self, size: int, bold: bool = False, italic: bool = False):
        key = (size, bold, italic)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.SysFont(self.font_name, size, bold=bold,
                                                   italic=italic)
        return self._fonts[key]

    def fit(self, text: str, size: int, max_width: int,
            bold: bool = False, italic: bool = False):
        """Шрифт не крупнее size, которым text помещается в max_width."""
        key = (text, size, max_width, bold, italic)
        if key not in self._sizes:
            self._sizes[key] = self.fit_size(
                lambda value, candidate: self.font(candidate, bold, italic).size(value)[0],
                text, max_width, size, self.MIN_SIZE)
        return self.font(self._sizes[key], bold, italic)

    def place(self, key: str):
        """Шрифт, которым перевод надписи key помещается в своё место."""
        size, bold, italic, width = self.PLACES[key]
        return self.fit(self.tr(key), size, width, bold, italic)

    def draw_slot(self, surface, text: str, font, cursor, color, slot=None) -> tuple:
        """Рисует надпись на своём месте. Возвращает (x, y) под надписью."""
        x, y = cursor.position(cursor.take(slot))
        label = font.render(text, 1, color)
        surface.blit(label, (x, y))
        return (x, y + label.get_height())

    def draw_title(self, surface, xy: tuple) -> None:
        """Рисует название игры."""
        label = self.font(60, bold=True, italic=True).render(self.TITLE, 1, self.TITLE_COLOR)
        surface.blit(label, xy)

    @staticmethod
    def fit_size(measure, text: str, max_width: int, size: int, min_size: int) -> int:
        """Наибольший кегль не выше size, при котором text не шире max_width."""
        while size > min_size and measure(text, size) > max_width:
            size -= 1
        return size
