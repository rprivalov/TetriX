"""Экран настроек."""
import pygame


class SettingsView:
    SIZE = (640, 568)
    FONT = "arial"
    ROW_TOP, ROW_STEP = 90, 44
    NAME_X, LEFT_X, VALUE_X, RIGHT_X = 50, 340, 450, 560
    VALUE_WIDTH = 180  # между «<» и «>»
    LANGUAGE_NAMES = {  # самоназвания, не переводятся
        "en": "English", "ru": "Русский", "fr": "Français",
        "de": "Deutsch", "es": "Español", "it": "Italiano",
    }
    BACKGROUND = (0, 0, 0)
    TEXT_COLOR = (222, 222, 222)
    VALUE_COLOR = (255, 255, 0)
    LOCKED_COLOR = (110, 110, 110)  # параметр задан уровнем сложности
    HINT_COLOR = (150, 150, 150)
    SELECTED_COLOR = (100, 255, 100)

    def __init__(self, text):
        self.text = text
        self.hitboxes = []  # (прямоугольник, номер строки, направление)

    def draw(self, surface, settings, rows: tuple, selected: int, warning: bool) -> None:
        """Рисует строки rows; последняя из них — кнопка запуска."""
        surface.fill(self.BACKGROUND)
        self.hitboxes = []
        center_x = self.SIZE[0] // 2
        self._label(surface, "settings", self.TEXT_COLOR, center=(center_x, 45))
        for index, row in enumerate(rows):
            y = self.ROW_TOP + index * self.ROW_STEP + 20
            if index == len(rows) - 1:
                area = pygame.Rect(center_x - 150, y - 4, 300, 56)
                self._label(surface, row, self.TEXT_COLOR, center=area.center)
                self.hitboxes.append((area, index, 0))
            else:
                area = pygame.Rect(30, y - 19, 580, 38)
                self._draw_row(surface, settings, row, index, y)
            if index == selected:
                pygame.draw.rect(surface, self.SELECTED_COLOR, area, 2)
        if warning:
            self._draw_warning(surface)
        self._label(surface, "hint", self.HINT_COLOR, center=(center_x, self.SIZE[1] - 18))

    def hit(self, position: tuple):
        """Номер строки и направление под указателем мыши или None."""
        for area, index, direction in self.hitboxes:
            if area.collidepoint(position):
                return index, direction
        return None

    def _draw_row(self, surface, settings, row: str, index: int, y: int) -> None:
        self._label(surface, row, self.TEXT_COLOR, midleft=(self.NAME_X, y))
        value = self._value(settings, row)
        color = self.LOCKED_COLOR if settings.locked(row) else self.VALUE_COLOR
        self._put(surface, value, self.text.fit(value, 24, self.VALUE_WIDTH),
                  color, center=(self.VALUE_X, y))
        for x, sign, direction in ((self.LEFT_X, "<", -1), (self.RIGHT_X, ">", 1)):
            self._put(surface, sign, self.text.font(24), color, center=(x, y))
            self.hitboxes.append((pygame.Rect(x - 18, y - 18, 36, 36), index, direction))

    def _value(self, settings, row: str) -> str:
        if row == "difficulty":
            return self.text.tr(settings.difficulty.value)
        if row == "show_grid":
            return self.text.tr("on" if settings.show_grid else "off")
        if row == "language":
            return self.LANGUAGE_NAMES[settings.language]
        return str(getattr(settings, row))

    def _draw_warning(self, surface) -> None:
        self._label(surface, "warning_screen", self.VALUE_COLOR,
                    center=(self.SIZE[0] // 2, self.SIZE[1] - 42))

    def _label(self, surface, key: str, color: tuple, **anchor) -> None:
        """Переведённая надпись key."""
        self._put(surface, self.text.tr(key), self.text.place(key), color, **anchor)

    @staticmethod
    def _put(surface, text: str, font, color: tuple, **anchor) -> None:
        """anchor: точка привязки, например center=(x, y)."""
        image = font.render(text, 1, color)
        surface.blit(image, image.get_rect(**anchor))
