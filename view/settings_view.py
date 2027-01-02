"""Экран настроек."""
import pygame

from model.slot_cursor import SlotCursor


class SettingsView:
    SIZE = (700, 650)
    NAME_X = 210     # колонка названий
    VALUE_X = 410    # колонка значений
    HINT_X = 515     # подсказка справа от выбранной строки
    ROW_STEP = 45
    ROW_WIDTH = 300  # рамка строки и кнопки
    CHECKBOX_SIZE = 20
    LANGUAGE_WIDTH = 85  # название языка внутри рамки выбора
    LANGUAGE_NAMES = {  # самоназвания, не переводятся
        "en": "English", "ru": "Русский", "fr": "Français",
        "de": "Deutsch", "es": "Español", "it": "Italiano",
    }
    BACKGROUND = (0, 0, 0)
    TEXT_COLOR = (255, 255, 255)
    NAME_COLOR = (200, 200, 200)
    VALUE_COLOR = (255, 255, 0)
    HINT_COLOR = (150, 150, 150)
    SELECTED_COLOR = (100, 255, 100)

    def __init__(self, text):
        self.text = text
        self.start_rect = None  # кнопка, место задаёт draw

    def draw(self, surface, settings, rows: tuple, selected: int,
             hint_key: str, warning: bool) -> None:
        """Рисует строки rows; последняя из них — кнопка запуска."""
        surface.fill(self.BACKGROUND)
        top = self._draw_header(surface)
        *names, start = rows
        selected_rect = self._draw_rows(surface, settings, names, selected, top)
        self.start_rect = pygame.Rect(self.NAME_X - 10,
                                      top + len(names) * self.ROW_STEP + 15,
                                      self.ROW_WIDTH, 66)
        if selected == len(names):
            selected_rect = self.start_rect
            pygame.draw.rect(surface, self.SELECTED_COLOR, self.start_rect, 3)
        label = self.text.place(start).render(self.text.tr(start), 1, self.TEXT_COLOR)
        surface.blit(label, label.get_rect(center=self.start_rect.center))

        hint = self.text.place(hint_key).render(self.text.tr(hint_key), 1, self.HINT_COLOR)
        surface.blit(hint, (self.HINT_X, selected_rect.centery - hint.get_height() // 2))
        if warning:
            self._draw_warning(surface)

    def hit_start(self, position: tuple) -> bool:
        """Указатель мыши на кнопке запуска."""
        return self.start_rect.collidepoint(position)

    def row_positions(self, slot: int, top: int) -> tuple:
        """Позиции названия и значения в строке slot."""
        return (SlotCursor((self.NAME_X, top), self.ROW_STEP, slot).position(slot),
                SlotCursor((self.VALUE_X, top), self.ROW_STEP, slot).position(slot))

    def _draw_header(self, surface) -> int:
        """Название игры и заголовок. Возвращает верх таблицы."""
        center_x = self.SIZE[0] // 2
        y = self.text.draw_title(surface, (0, 10), center_x) + 20
        label = self.text.place("settings").render(self.text.tr("settings"), 1,
                                                   self.TEXT_COLOR)
        surface.blit(label, (center_x - label.get_width() // 2, y))
        return y + label.get_height() + 20

    def _draw_rows(self, surface, settings, names: list, selected: int, top: int):
        """Рисует названия и значения. Возвращает рамку выбранной строки."""
        font = self.text.font(24)
        selected_rect = None
        for index, name in enumerate(names):
            name_xy, value_xy = self.row_positions(index + 1, top)
            row = pygame.Rect(name_xy[0] - 10, name_xy[1], self.ROW_WIDTH, font.get_height())
            if index == selected:
                selected_rect = row
                pygame.draw.rect(surface, self.SELECTED_COLOR, row.inflate(0, 8), 3)
            label = self.text.place(name).render(self.text.tr(name), 1, self.NAME_COLOR)
            surface.blit(label, name_xy)
            if name == "show_grid":
                box_y = row.centery - self.CHECKBOX_SIZE // 2
                self._draw_checkbox(surface, (value_xy[0], box_y), settings.show_grid)
            else:
                self._draw_value(surface, settings, name, font, value_xy)
        return selected_rect

    def _draw_value(self, surface, settings, name: str, font, position: tuple) -> None:
        value = str(getattr(settings, name))
        if name == "language":
            value = self.LANGUAGE_NAMES[value]
            font = self.text.fit(value, 24, self.LANGUAGE_WIDTH)
        surface.blit(font.render(value, 1, self.VALUE_COLOR), position)

    def _draw_checkbox(self, surface, xy: tuple, checked: bool) -> None:
        """Рисует квадрат, при checked с галочкой."""
        x, y = xy
        size = self.CHECKBOX_SIZE
        pygame.draw.rect(surface, self.VALUE_COLOR, (x, y, size, size), 2)
        if checked:
            points = [(x + 4, y + size // 2), (x + size // 2 - 1, y + size - 5),
                      (x + size - 4, y + 4)]
            pygame.draw.lines(surface, self.VALUE_COLOR, False, points, 3)

    def _draw_warning(self, surface) -> None:
        label = self.text.place("warning_screen").render(
            self.text.tr("warning_screen"), 1, self.VALUE_COLOR)
        surface.blit(label, (self.SIZE[0] // 2 - label.get_width() // 2, self.SIZE[1] - 100))
