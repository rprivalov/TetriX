"""Управление экраном настроек."""
import pygame

from controller.action import Action


class SettingsController:
    START = "start_game"  # последняя строка — кнопка запуска
    ROWS = ("block_size", "board_width", "board_height", "show_grid", "language", START)

    def __init__(self, settings, limits, translator, store, view=None):
        self.settings = settings
        self.limits = limits
        self.translator = translator
        self.store = store
        self.view = view
        self.selected = 0

    @property
    def row(self) -> str:
        return self.ROWS[self.selected]

    @property
    def hint_key(self) -> str:
        """Ключ подсказки для выбранной строки."""
        return {self.START: "hint_start", "show_grid": "hint_toggle"}.get(
            self.row, "hint_change")

    def handle_event(self, event):
        """Возвращает Action.START, Action.QUIT или None."""
        if event.type == pygame.QUIT:
            return Action.QUIT
        if event.type == pygame.KEYDOWN:
            return self._handle_key(event.key)
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.view.hit_start(event.pos)):
            return Action.START
        return None

    def _handle_key(self, key):
        if key == pygame.K_ESCAPE:
            return Action.QUIT
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return Action.START
        if key == pygame.K_SPACE:
            if self.row == self.START:
                return Action.START
            if self.row == "show_grid":
                self.settings.toggle(self.row)
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self._move(1 if key == pygame.K_DOWN else -1)
        elif key in (pygame.K_LEFT, pygame.K_RIGHT) and self.row != self.START:
            self._change(1 if key == pygame.K_RIGHT else -1)
        return None

    def _move(self, direction: int) -> None:
        """Переходит на соседнюю строку по кругу."""
        self.selected = (self.selected + direction) % len(self.ROWS)

    def _change(self, direction: int) -> None:
        """Меняет настройку. Язык сразу применяется и сохраняется."""
        self.settings.change(self.row, direction)
        if self.row == "language":
            self.translator.set_language(self.settings.language)
            self.store.save(self.settings)
        self.settings.fit_to(self.limits)
