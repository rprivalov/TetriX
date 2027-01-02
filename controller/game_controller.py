"""Управление партией с клавиатуры."""
import pygame

from controller.action import Action


class GameController:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        """Возвращает Action.BACK, Action.QUIT или None."""
        if event.type == pygame.QUIT:
            return Action.QUIT
        if event.type == pygame.KEYDOWN:
            return self._handle_key(event.key)
        return None

    def _handle_key(self, key):
        if key == pygame.K_ESCAPE:
            return Action.BACK
        if key == pygame.K_p:
            self.game.toggle_pause()
        elif key == pygame.K_LEFT:
            self.game.move(-1)
        elif key == pygame.K_RIGHT:
            self.game.move(1)
        elif key == pygame.K_UP:
            self.game.rotate()
        elif key == pygame.K_DOWN:
            self.game.soft_drop()
        elif key == pygame.K_SPACE:
            self.game.hard_drop()
        return None
