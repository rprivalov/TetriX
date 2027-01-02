"""Приложение: запуск pygame, переключение экранов и сохранение."""
import os
import random
from pathlib import Path

import pygame

from controller.action import Action
from controller.game_controller import GameController
from controller.game_over_controller import GameOverController
from controller.settings_controller import SettingsController
from model.game import Game
from model.game_layout import GameLayout
from model.highscore_store import HighscoreStore
from model.screen_limits import ScreenLimits
from model.settings_store import SettingsStore
from model.translator import Translator
from view.game_view import GameView
from view.settings_view import SettingsView
from view.text_painter import TextPainter


class App:
    KEY_REPEAT = (300, 50)  # в меню; в игре повтор выключен

    def __init__(self, base_dir: Path, title: str):
        """base_dir: папка с файлами настроек, рекорда и переводов."""
        self.title = title
        self.store = SettingsStore(base_dir / "tetrix_config.json")
        self.highscores = HighscoreStore(base_dir / "tetrix_highscore.json")
        self.translator = Translator(base_dir / "tetrix_i18n.json")
        self.rng = random.Random()

    def run(self) -> None:
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        pygame.init()
        try:
            self.prepare()
            self._menu_loop()
            self.store.save(self.settings)  # все пути выхода из меню
        finally:
            pygame.quit()

    def prepare(self) -> None:
        """Загружает настройки, создаёт объекты и открывает меню."""
        self.limits = ScreenLimits(*self.screen_size())
        self.settings = self.store.load()
        self.translator.set_language(self.settings.language)
        self.settings.fit_to(self.limits)
        self.text = TextPainter(self.translator)
        self.settings_view = SettingsView(TextPainter(self.translator, SettingsView.FONT))
        self.menu = SettingsController(self.settings, self.limits, self.translator,
                                       self.store, self.settings_view)
        self._open_menu()

    def play(self) -> bool:
        """Проводит партию. True: вернуться в меню, False: окно закрыто."""
        layout = GameLayout(self.settings)
        screen = self._open_window(layout.window_size)
        pygame.key.set_repeat(0, 0)
        game = Game(self.settings, self.rng)
        controller = GameController(game)
        view = GameView(self.text, layout, self.settings.show_grid)
        clock = pygame.time.Clock()
        high_score = self.highscores.load()

        while not game.over:
            game.begin_frame(clock.get_rawtime())
            clock.tick()
            for event in pygame.event.get():
                action = controller.handle_event(event)
                if action is not None:
                    self._save_game(game)
                    return action == Action.BACK
            game.end_frame()
            view.draw(screen, game, high_score)
            pygame.display.update()

        self._save_game(game)
        view.draw_game_over(screen, game.score, game.score > high_score)
        pygame.display.update()
        return GameOverController().wait()

    @staticmethod
    def screen_size() -> tuple:
        info = pygame.display.Info()
        return (info.current_w, info.current_h)

    def _menu_loop(self) -> None:
        running = True
        while running:
            self._draw_menu()
            for event in pygame.event.get():
                action = self.menu.handle_event(event)
                if action == Action.QUIT:
                    running = False
                elif action == Action.START:
                    running = self._launch()
                    break  # остальные события относились к меню

    def _draw_menu(self) -> None:
        warning = self.limits.too_big(GameLayout(self.settings))
        self.settings_view.draw(self.screen, self.settings, self.menu.ROWS,
                                self.menu.selected, warning)
        pygame.display.update()

    def _launch(self) -> bool:
        """Запускает партию и возвращает меню. False, если окно закрыли."""
        self.store.save(self.settings)
        if not self.play():
            return False
        self._open_menu()
        pygame.event.clear()
        return True

    def _open_menu(self) -> None:
        self.screen = self._open_window(SettingsView.SIZE)
        pygame.key.set_repeat(*self.KEY_REPEAT)

    def _open_window(self, size: tuple):
        """Создаёт окно заново, чтобы оно открывалось по центру экрана."""
        pygame.display.quit()
        pygame.display.init()
        screen = pygame.display.set_mode(size)
        pygame.display.set_caption(self.title)
        return screen

    def _save_game(self, game: Game) -> None:
        self.highscores.save(game.score)
        self.store.save(self.settings)
