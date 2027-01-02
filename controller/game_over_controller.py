"""Ожидание после конца игры."""
import pygame


class GameOverController:
    TIMEOUT_MS = 30000   # сколько держать надпись конца игры
    KEY_GUARD_MS = 500   # клавиши сразу после проигрыша не считаются
    FPS = 30

    def wait(self) -> bool:
        """Ждёт клавишу или таймаут. Возвращает False, если окно закрыли."""
        pygame.event.clear()  # нажатия, сделанные во время игры
        clock = pygame.time.Clock()
        start = pygame.time.get_ticks()
        while True:
            elapsed = pygame.time.get_ticks() - start
            key_pressed = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN:
                    key_pressed = True
            if self.finished(elapsed, key_pressed):
                return True
            clock.tick(self.FPS)

    def finished(self, elapsed_ms: int, key_pressed: bool) -> bool:
        """True, когда пора убрать надпись конца игры."""
        if elapsed_ms >= self.TIMEOUT_MS:
            return True
        return key_pressed and elapsed_ms >= self.KEY_GUARD_MS
